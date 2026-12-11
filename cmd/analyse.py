#!/usr/bin/env python3
"""Summarise results/: which settings gave which answers, and where they first differ."""
import collections, glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/results"

def rows(path):
    out = [json.loads(l) for l in open(path)]
    return out[0], [r for r in out[1:] if "tokens" in r]

def key(toks):
    return hashlib.sha256(json.dumps(toks).encode()).hexdigest()[:8]

MARKERS = 4                                            # <think>, newline, </think>, newline before the visible answer

def split(a, b):
    return next((i + 1 - MARKERS for i, (x, y) in enumerate(zip(a, b)) if x != y), None)

def knobs():
    data = collections.defaultdict(dict)                    # prompt -> (ub, rep) -> tokens
    hdr = None
    for f in sorted(glob.glob(f"{RES}/knobs-ub*-rep*.jsonl")):
        hdr, rs = rows(f)
        for r in rs:
            data[r["prompt"]][(r["ub"], r["rep"])] = r["tokens"]
    if not data:
        return
    ubs = sorted({u for d in data.values() for u, _ in d})
    reps = sorted({r for d in data.values() for _, r in d})
    print(f"## knobs\n\nbuild {hdr['build_info']}, {hdr['cpu']}, {hdr['cores']} cores, avx2={hdr['avx2']} avx512f={hdr['avx512f']}\n")
    print("Repeatable across fresh servers:", all(len({key(d[(u, r)]) for r in reps}) == 1 for d in data.values() for u in ubs),
          f"({len(reps)} repetitions x {len(ubs)} settings x {len(data)} prompts)\n")
    print("| Prompt | " + " | ".join(f"-ub {u}" for u in ubs) + " | Distinct answers |\n|---|" + "---|" * (len(ubs) + 1))
    for p, d in sorted(data.items()):
        names, cells = {}, []
        for u in ubs:
            k = key(d[(u, reps[0])])
            names.setdefault(k, chr(65 + len(names)))
            cells.append(names[k])
        print(f"| {p + 1} | " + " | ".join(cells) + f" | {len(names)} |")
    print("\nFirst token of the visible answer where each setting differs from -ub 512 (blank = identical):\n")
    print("| Prompt | " + " | ".join(f"-ub {u}" for u in ubs[:-1]) + " |\n|---|" + "---|" * (len(ubs) - 1))
    for p, d in sorted(data.items()):
        ref = d[(ubs[-1], reps[0])]
        print(f"| {p + 1} | " + " | ".join(str(split(d[(u, reps[0])], ref) or "") for u in ubs[:-1]) + " |")
    print()
    for p, d in sorted(data.items()):
        ref = d[(ubs[-1], reps[0])]
        for u in ubs[:-1]:
            s = split(d[(u, reps[0])], ref)
            if s:
                t = d[(u, reps[0])]
                print(f"prompt {p + 1}, -ub {u} vs 512, token {s}: ...{''.join(ref[max(MARKERS, s + MARKERS - 9):s + MARKERS - 1])!r} then {ref[s + MARKERS - 1]!r} vs {t[s + MARKERS - 1]!r}")
                break

def crowd():
    for mode in ("alone", "crowd"):
        f = f"{RES}/crowd-{mode}.jsonl"
        if not os.path.exists(f):
            continue
        lines = [json.loads(l) for l in open(f)]
        rs = [r for r in lines if "tokens" in r and "i" in r]
        foot = next((r for r in lines if r.get("footer")), {})
        c = collections.Counter(key(r["tokens"]) for r in rs)
        print(f"## crowd: {mode}\n\n{len(rs)} runs, {len(c)} distinct answers, counts {sorted(c.values(), reverse=True)}; filler {foot.get('filler')}")
        b, a = foot.get("metrics_before", {}), foot.get("metrics_after", {})
        if a:
            print("server counters during this phase:", {k: round(a[k] - b.get(k, 0), 1) for k in a if k.endswith("_total")}, "\n")

def threads():
    data = collections.defaultdict(dict)
    for f in sorted(glob.glob(f"{RES}/threads-t*.jsonl")):
        for r in rows(f)[1]:
            data[r["prompt"]][r["threads"]] = key(r["tokens"])
    if data:
        ts = sorted({t for d in data.values() for t in d})
        print(f"## threads (-ub 512)\n\nthread counts {ts}: distinct answers per prompt", [len(set(d.values())) for _, d in sorted(data.items())], "\n")

if __name__ == "__main__":
    knobs(); threads(); crowd()
