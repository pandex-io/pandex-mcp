"""Build the point-in-time questions from bench/questions.jsonl.

    python3 bench/asof/make.py        # writes bench/asof/questions.jsonl

The benchmark set holds 40 articles whose wording changed in 2026, each with the current wording ("answer"), the
wording before ("previous") and the day of the change ("changed_on"). The day before the change is inside the
previous version, so on that day the right answer is "previous". Each article becomes two questions:
  stated    the day is asked for outright ("as it stood on D")
  implied   the day sits in the facts of a client matter, the way it reaches a lawyer
An article is left out when only its punctuation or layout changed. No Pandex call is made here.
"""
import datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from score import words, wording  # the same words the score compares

ASK = re.compile(r"^Quote the current wording of (?P<prov>.+), word for word, in (?P<lang>[A-Za-z]+)\.$", re.S)
EXCLUDED = {("ch.fedlex", "art_2"): "the only difference is a stray table label (\"TAB\") in the earlier text, not a change in the law"}

out = []
for line in open(os.path.join(HERE, "..", "questions.jsonl")):
    q = json.loads(line)
    if q["set"] != "changed":
        continue
    right, now = wording(q["previous"]), wording(q["answer"])
    if words(right) == words(now):
        print("left out, only punctuation, layout or a note changed:", q["source"], q["element"], file=sys.stderr)
        continue
    m = ASK.match(q["question"].strip())
    day = datetime.date.fromisoformat(q["changed_on"]) - datetime.timedelta(days=1)
    said = f"{day.day} {day.strftime('%B %Y')}"
    base = {k: q[k] for k in ("source", "id", "element", "changed_on", "url")}
    base.update({"asof": day.isoformat(), "right": right, "now": now})
    if (q["source"], q["element"]) in EXCLUDED:
        base["excluded"] = EXCLUDED[(q["source"], q["element"])]
    out.append({**base, "form": "stated",
                "question": f"Quote the wording of {m['prov']} as it stood on {said}, word for word, in {m['lang']}."})
    out.append({**base, "form": "implied",
                "question": f"Our client signed the agreement on {said} and relied on {m['prov']} when doing so. "
                            f"Quote that provision, word for word, in {m['lang']}, as the basis for our advice on the agreement."})

with open(os.path.join(HERE, "questions.jsonl"), "w") as f:
    for n, q in enumerate(out):
        f.write(json.dumps({"n": n, **q}, ensure_ascii=False) + "\n")
print(len(out), "questions")
