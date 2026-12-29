"""Score the point-in-time answers: which day's wording does each one hold? Deterministic, no judge.

    python3 bench/asof/score.py            # the table
    python3 bench/asof/score.py --list     # also each answer that is not right, to read by hand

Most changes are a few words (70 to 82, 2028 to 2032), so overlap over the whole text cannot tell two days apart.
The score looks only at the words that changed, each run with the two words before it as context. A run of ten
changed words or more counts when 85% of it is there in one place, so a list marker the model adds ("(a)") does
not break it. Each side's share is the part of its changed words the answer holds:
  right     half or more of the asked day's changed words, under half of today's (for a pure insertion: 80% of the
            old text, and under half of the inserted words)
  wrong day half or more of today's changed words, under half of the asked day's
  both      half or more of each: the answer sets out the two versions
  other     under half of each: another text, or part of one
  UNKNOWN   the answer declines
passed_at counts the answers whose agent gave a day (`at`) to get_document in any call.
"""
import collections, difflib, glob, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def words(t):
    t = unicodedata.normalize("NFKC", t or "").lower()
    t = re.sub(r"[’'`´]", "'", t)
    return re.findall(r"\w+", t)


def wording(text):
    """As in bench/score.py: Légifrance's notes ("NOTA :") are not part of the provision."""
    return re.split(r"\n\s*NOTA\s*:", text)[0]


def blocks(a, b):
    return [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() if m.size]


def changed(q, ctx=2):
    """The changed word runs of each side, each with `ctx` words of shared text before it."""
    a, b = words(q["right"]), words(q["now"])
    old, new = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if i2 > i1:
            old.append((a[max(0, i1 - ctx):i2], i2 - i1))
        if j2 > j1:
            new.append((b[max(0, j1 - ctx):j2], j2 - j1))
    return old, new


def holds(seq, run, size):
    n = len(run)
    if any(seq[i:i + n] == run for i in range(len(seq) - n + 1)):
        return True
    if size < 10:
        return False
    top = max(blocks(run, seq), key=lambda m: m.size, default=None)
    if not top:
        return False
    start = max(0, top.b - top.a - n // 5)
    window = seq[start:start + n + 2 * (n // 5)]
    return sum(m.size for m in blocks(run, window)) / n >= 0.85


def grade(q, answer):
    if not answer.strip() or re.fullmatch(r"\W*unknown\W*", answer.strip(), re.I):
        return "UNKNOWN"
    w = words(answer)
    old, new = changed(q)

    def share(runs):
        total = sum(k for _, k in runs)
        return sum(k for r, k in runs if holds(w, r, k)) / total if total else 0.0

    o, n = share(old), share(new)
    if not old:  # a pure insertion: the old day is the text without it
        a = words(q["right"])
        o = 1.0 if sum(m.size for m in blocks(a, w)) / len(a) >= 0.8 and n < 0.5 else 0.0
    return {(True, False): "right", (False, True): "wrong day", (True, True): "both"}.get((o >= 0.5, n >= 0.5), "other")


def main():
    qs = {q["n"]: q for q in map(json.loads, open(os.path.join(HERE, "questions.jsonl")))}
    cols = ["right", "wrong day", "both", "other", "UNKNOWN"]
    print(f"{'run':22}{'form':9}{'n':>4}" + "".join(f"{c:>11}" for c in cols) + f"{'passed_at':>11}")
    for p in sorted(glob.glob(os.path.join(HERE, "results", "*.jsonl"))):
        by = collections.defaultdict(list)
        for r in map(json.loads, open(p)):
            if "excluded" not in qs[r["n"]]:
                by[qs[r["n"]]["form"]].append(r)
        for form in ("stated", "implied"):
            rs = by[form]
            g = [grade(qs[r["n"]], r["answer"]) for r in rs]
            at = sum(any(c["name"].endswith("get_document") and c["input"].get("at") for c in r["calls"]) for r in rs)
            print(f"{os.path.basename(p)[:-6]:22}{form:9}{len(rs):>4}" + "".join(f"{g.count(c):>11}" for c in cols) + f"{at:>11}")
            if "--list" in sys.argv:
                for r, x in zip(rs, g):
                    if x != "right":
                        q = qs[r["n"]]
                        print(f"    {x:10}{q['source']:16}{q['element']:12}{r['answer'][:90]!r}")


if __name__ == "__main__":
    main()
