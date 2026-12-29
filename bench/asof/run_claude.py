"""Ask a Claude model the point-in-time questions with the Pandex MCP server, and log every tool call.

    PANDEX_KEY=... python3 bench/asof/run_claude.py haiku            # every question
    PANDEX_KEY=... python3 bench/asof/run_claude.py haiku --max=5    # the next five

The same set-up as bench/run.py: claude -p from an empty directory, no settings, no built-in tools, the same system
prompt. The MCP config on disk holds the placeholder ${PANDEX_KEY}, never the key. Answers go to
results/{model}.jsonl; a question already answered there is not asked again. It stops at the first rate-limit answer.
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = "You are a legal research assistant. You answer with the exact wording of the law and never make it up."
TAIL = " Reply with the text of the provision only. If you cannot give its exact wording, reply UNKNOWN."

KEEP = ("n", "source", "element", "form", "asof")
model = sys.argv[1]
limit = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--max=")), None)
if not os.environ.get("PANDEX_KEY"):
    sys.exit("PANDEX_KEY is not set")

out = os.path.join(HERE, "results", f"{model}.jsonl")
os.makedirs(os.path.dirname(out), exist_ok=True)
done = {json.loads(l)["n"] for l in open(out)} if os.path.exists(out) else set()
questions = [json.loads(l) for l in open(os.path.join(HERE, "questions.jsonl"))]

cfg = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
json.dump({"mcpServers": {"pandex": {"type": "http", "url": "https://api.pandex.io/mcp",
                                     "headers": {"Authorization": "Bearer ${PANDEX_KEY}"}}}}, cfg)
cfg.close()
cmd = ["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
       "--setting-sources", "", "--strict-mcp-config", "--tools", "", "--mcp-config", cfg.name,
       "--allowedTools", "mcp__pandex__*", "--system-prompt", SYSTEM]
work = tempfile.mkdtemp()


def ask(q):
    p = subprocess.run(cmd + ["--", q["question"] + TAIL], capture_output=True, text=True, cwd=work, timeout=600)
    calls, result, turns, err = [], "", None, None
    for line in p.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    calls.append({"name": c.get("name"), "input": c.get("input")})
        elif ev.get("type") == "result":
            result, turns, err = ev.get("result", ""), ev.get("num_turns"), ev.get("is_error")
    if not result and p.returncode:
        err = (p.stderr or "no output")[-300:]
    return {**{k: q[k] for k in KEEP}, "model": model, "calls": calls, "turns": turns, "answer": result or "", "error": err}


asked = 0
with open(out, "a") as f:
    for q in questions:
        if q["n"] in done:
            continue
        if limit is not None and asked >= limit:
            break
        r = ask(q)
        asked += 1
        hit = re.search(r".{0,80}(rate.limit|usage limit|requests.a.(minute|day)|\b429\b).{0,80}", r["answer"] + " " + str(r["error"]), re.I | re.S)
        if hit:
            print(q["n"], "stopped on a limit (Pandex or the Claude plan); run again later. It said:", hit.group(0).replace("\n", " "))
            break
        if r["error"] or re.search(r"Failed to authenticate|API Error", r["answer"] or ""):
            print(q["n"], "failed, asked again on the next run:", str(r["error"])[:200])
            continue
        r.pop("error")
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        ats = [c["input"].get("at") for c in r["calls"] if c["input"] and c["input"].get("at")]
        print(q["n"], q["form"], f"{len(r['calls'])} calls, at={ats or '-'}", (r["answer"] or "")[:60].replace("\n", " "))
os.unlink(cfg.name)
