"""Ask a model behind an OpenAI-compatible API the point-in-time questions with the Pandex MCP tools, and log every call.

    PANDEX_KEY=... GEMINI_API_KEY=... python3 bench/asof/run_api.py flashlite
    PANDEX_KEY=... OPENAI_API_KEY=... python3 bench/asof/run_api.py luna --max=5

The model sees what any MCP client would hand it: the server's own tool list, read live from tools/list and turned into
function tools. Same system prompt and question tail as bench/run.py. Four arms change one thing each:
  --skill      the text of skills/legal-research in the system prompt
  --hint       one sentence added to get_document's description
  --nudge      a line at the top of get_document's reply when it was read without `at`
  --datefirst  the model is first asked for the day of the facts, and that day goes into its instructions
Answers go to results/{model}[-{arm}].jsonl; a question already answered there is not asked again.
"""
import http.client, json, os, re, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = "You are a legal research assistant. You answer with the exact wording of the law and never make it up."
TAIL = " Reply with the text of the provision only. If you cannot give its exact wording, reply UNKNOWN."
MAX_TURNS = 12
MODELS = {
    "luna": ("https://api.openai.com/v1/chat/completions", "gpt-6-luna", "OPENAI_API_KEY"),  # reasoning off: see EXTRA
    "flashlite": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "gemini-3.1-flash-lite", "GEMINI_API_KEY"),
}

# chat/completions takes function tools from gpt-6-luna only with reasoning off (the API says so on a 400)
EXTRA = {"luna": {"reasoning_effort": "none"}}

name = sys.argv[1]
skill = "--skill" in sys.argv
datefirst = "--datefirst" in sys.argv  # arm "datefirst": the agent first works out the day of the facts, then researches
DATE_Q = ("Read the request below. On what single day do its facts take place (a signing, an act, a decision)? "
          "Reply with that day as YYYY-MM-DD, or NONE if it names no such day.\n\n<request>\n{}\n</request>")
nudge = "--nudge" in sys.argv  # arm "nudge": a line added to get_document's reply when it was read without `at`
hint = "--hint" in sys.argv  # arm "hint": one sentence added to get_document's own description, a change Pandex could ship
HINT = (" When the question or its facts tie the matter to a day (a contract signed, an act done, a decision taken),"
        " pass that day as `at`: today's text may not be the one that applied.")
limit = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--max=")), None)
url, model_id, key_env = MODELS[name]
for k in ("PANDEX_KEY", key_env):
    if not os.environ.get(k):
        sys.exit(f"{k} is not set")


def post(u, body, headers, tries=3):
    req = urllib.request.Request(u, json.dumps(body).encode(), {"content-type": "application/json", **headers})
    for t in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read().decode()[:1000]
        except (http.client.HTTPException, urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if t == tries - 1:  # a dropped connection is retried, then reported as an error row
                return 599, {}, f"connection: {e!r}"[:300]
            time.sleep(5 * (t + 1))


def rpc_json(text):
    """A JSON-RPC reply, sent either as plain JSON or as server-sent events."""
    for chunk in [text] + [l[5:] for l in text.splitlines() if l.startswith("data:")]:
        try:
            return json.loads(chunk)
        except ValueError:
            continue
    return {}


class Pandex:
    URL = "https://api.pandex.io/mcp"

    def __init__(self):
        self.h = {"authorization": f"Bearer {os.environ['PANDEX_KEY']}", "accept": "application/json, text/event-stream"}
        _, hd, _ = post(self.URL, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "asof-bench", "version": "1"}}}, self.h)
        if hd.get("mcp-session-id"):
            self.h["mcp-session-id"] = hd["mcp-session-id"]
        post(self.URL, {"jsonrpc": "2.0", "method": "notifications/initialized"}, self.h)
        self.n = 1

    def tools(self):
        self.n += 1
        return rpc_json(post(self.URL, {"jsonrpc": "2.0", "id": self.n, "method": "tools/list"}, self.h)[2])["result"]["tools"]

    def call(self, tool, args):
        self.n += 1
        st, _, txt = post(self.URL, {"jsonrpc": "2.0", "id": self.n, "method": "tools/call",
                                     "params": {"name": tool, "arguments": args}}, self.h)
        d = rpc_json(txt)
        if "result" in d:
            return "\n".join(c.get("text", "") for c in d["result"].get("content", []) if c.get("type") == "text")
        return f"Error {st}: {json.dumps(d.get('error') or txt)[:500]}"


px = Pandex()
tools = [{"type": "function", "function": {"name": t["name"], "description": t.get("description", ""),
                                           "parameters": t.get("inputSchema", {"type": "object", "properties": {}})}}
         for t in px.tools()]
if hint:
    for t in tools:
        if t["function"]["name"] == "get_document":
            t["function"]["description"] += HINT
system = SYSTEM
if skill:
    body = open(os.path.join(HERE, "..", "..", "skills", "legal-research", "SKILL.md")).read()
    system += "\n\n" + re.sub(r"\A---.*?---\s*", "", body, flags=re.S)
auth = {"authorization": f"Bearer {os.environ[key_env]}"}


def ask(q):
    calls, usage, sys_text = [], {"in": 0, "out": 0}, system
    if datefirst:
        st, _, txt = post(url, {"model": model_id, "messages": [{"role": "user", "content": DATE_Q.format(q["question"])}],
                                **EXTRA.get(name, {})}, auth)
        day = re.search(r"\d{4}-\d{2}-\d{2}", json.loads(txt)["choices"][0]["message"].get("content") or "") if st == 200 else None
        calls.append({"name": "datefirst", "input": {"day": day.group(0) if day else None}})
        if day:
            sys_text += (f"\n\nThe facts of this request take place on {day.group(0)}. Read every provision as it stood "
                         f"that day: pass at={day.group(0)} to get_document.")
    msgs = [{"role": "system", "content": sys_text}, {"role": "user", "content": q["question"] + TAIL}]
    for turn in range(1, MAX_TURNS + 1):
        st, _, txt = post(url, {"model": model_id, "messages": msgs, "tools": tools, **EXTRA.get(name, {})}, auth)
        if st != 200:
            return {"answer": "", "calls": calls, "turns": turn, "usage": usage, "error": f"HTTP {st}: {txt[:300]}"}
        d = json.loads(txt)
        u = d.get("usage") or {}
        usage["in"] += u.get("prompt_tokens", 0)
        usage["out"] += u.get("completion_tokens", 0)
        m = d["choices"][0]["message"]
        tcs = m.get("tool_calls") or []
        if not tcs:
            return {"answer": m.get("content") or "", "calls": calls, "turns": turn, "usage": usage, "error": None}
        msgs.append({"role": "assistant", "content": m.get("content"), "tool_calls": tcs})
        for tc in tcs:
            fn = tc["function"]["name"]
            try:
                args = json.loads(tc["function"].get("arguments") or "{}")
            except ValueError:
                args = {}
            calls.append({"name": fn, "input": args})
            reply = px.call(fn, args)
            if nudge and fn == "get_document" and not args.get("at"):
                since = sorted(set(re.findall(r"wording in force since (\d{4}-\d{2}-\d{2})", reply)))
                if since:
                    reply = (f"NOTE: this is today's wording, in force since {since[-1]}. If the matter concerns an "
                             f"earlier day, the wording then may differ: read it with at=YYYY-MM-DD.\n\n") + reply
            msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": reply[:60000]})
    return {"answer": "", "calls": calls, "turns": MAX_TURNS, "usage": usage, "error": "no answer within the turn limit"}


arm = "datefirst" if datefirst else "nudge" if nudge else "hint" if hint else "skill" if skill else ""
out = os.path.join(HERE, "results", f"{name}-{arm}.jsonl" if arm else f"{name}.jsonl")
os.makedirs(os.path.dirname(out), exist_ok=True)
done = {json.loads(l)["n"] for l in open(out)} if os.path.exists(out) else set()
asked = 0
with open(out, "a") as f:
    for q in (json.loads(l) for l in open(os.path.join(HERE, "questions.jsonl"))):
        if q["n"] in done:
            continue
        if limit is not None and asked >= limit:
            break
        r = {**{k: q[k] for k in ("n", "source", "element", "form", "asof")}, "model": model_id, **ask(q)}
        asked += 1
        if re.search(r"rate.limit|requests.a.(minute|day)|HTTP 429", r["answer"] + str(r["error"]), re.I):
            print(q["n"], "stopped: a rate limit. Run again later.", str(r["error"])[:200])
            break
        if r["error"]:
            print(q["n"], "failed, asked again on the next run:", str(r["error"])[:200])
            continue
        r.pop("error")
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
        f.flush()
        ats = [c["input"].get("at") for c in r["calls"] if c["input"].get("at")]
        print(q["n"], q["form"], f"{len(r['calls'])} calls, at={ats or '-'}", r["answer"][:60].replace("\n", " "))
