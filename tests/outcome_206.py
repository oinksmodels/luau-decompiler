"""Scratch: robust_r2 shard work (#210 truncation sampling, robust_r2's corruption rng) for several builds in one
process, interleaved per case. Compares accept/error and the exact result string of every input between the
REF build (first) and every other build; times each build per category, split at BIG.
outcome_206.py --shard K/N REF=BUILD OTHER=BUILD ...
"""
import argparse, hashlib, random, sys, time
from collections import defaultdict
from itertools import chain
import pluau, harness_r3 as H

FULL, EDGE = 4096, 2048
BIG = 49102
MAX_INTERIOR_COST = sum(range(EDGE, BIG - EDGE, 7))


def truncation_points(vlen):
    if vlen <= FULL:
        return range(1, vlen)
    stride = 7
    interior = range(EDGE, vlen - EDGE, stride)
    if vlen > BIG:
        while len(interior) * (interior[0] + interior[-1]) // 2 > MAX_INTERIOR_COST:
            stride += 2
            interior = range(EDGE, vlen - EDGE, stride)
    return chain(range(1, EDGE), interior, range(vlen - EDGE, vlen))


RUN = """local bc, forced, ctor, deinline = ...
local o = {header=false, vectorCtor=ctor, deinline=deinline}
if forced then o.forceDispatch = true end
local t = os.clock()
local ok, r = pcall(DEC.decompile, bc, o)
t = os.clock() - t
return ok, type(r), tostring(r), t"""


class Build:
    def __init__(self, label, path):
        self.label, self.L = label, pluau.Lua()
        self.L.globals().set("DEC", self.L.load_chunk(open(path).read(), name="=dec")()[0])
        self.f = self.L.load_chunk(RUN)

    def run(self, bc, forced, opts):
        ok, ty, r, t = self.f(self.L.create_string(bc), forced, *opts)
        r = r.as_bytes() if hasattr(r, "as_bytes") else str(r).encode()
        return (ok, ty, hashlib.sha256(r).hexdigest(), r[:160]), t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", required=True)
    ap.add_argument("--suite", default="all.luau")
    ap.add_argument("--nflip", type=int, default=300)
    ap.add_argument("builds", nargs="+")
    a = ap.parse_args()
    k, n = map(int, a.shard.split("/"))
    specs = [b.split("=", 1) for b in a.builds]
    builds = [Build(lab, p) for lab, p in specs]
    labels = [b.label for b in builds]
    _k, offs = H.code_offsets(open(specs[0][1]).read())
    cases = [c for i, c in enumerate(H.load_cases(a.suite)) if i % n == k]
    rng = random.Random(1234)
    T = {lab: defaultdict(float) for lab in labels}
    N = defaultdict(int)
    diffs = defaultdict(int)
    shown = 0
    accepted = {lab: 0 for lab in labels}
    t0 = time.time()
    for ci, (name, src) in enumerate(cases):
        allowed, opts = H.case_directives(src)
        force_plain = "normal" not in allowed and "forced" in allowed
        items = []
        for O, g in ((0, 0), (2, 2), (1, 1)):
            bc = H.compile_src(src, O, g)
            if bc[:1] == b"\x00":
                continue
            variants = []
            if "normal" in allowed or force_plain:
                variants.append((bc, force_plain))
            if "roblox" in allowed:
                variants.append((H.roblox_encode(bc, offs(bc))[:-24], False))
            for v, forced in variants:
                size = "big" if len(v) > BIG else "small"
                items.append(("clean", size, v, forced))
                for p in truncation_points(len(v)):
                    items.append(("trunc", size, v[:p], forced))
            fi, ff = variants[0]
            size = "big" if len(fi) > BIG else "small"
            for _ in range(a.nflip // 10):
                b = bytearray(fi)
                for _ in range(rng.randint(1, 4)):
                    b[rng.randrange(1, len(b))] = rng.randrange(256)
                items.append(("flip", size, bytes(b), ff))
        res = {}
        for b in builds[ci % len(builds):] + builds[:ci % len(builds)]:
            out = []
            for cat, size, bc, forced in items:
                r, t = b.run(bc, forced, opts)
                T[b.label][(cat, size)] += t
                if cat == "trunc" and r[0]:
                    accepted[b.label] += 1
                out.append(r)
            res[b.label] = out
        for cat, size, _bc, _f in items:
            N[(cat, size)] += 1
        ref = res[labels[0]]
        for lab in labels[1:]:
            for it, x, y in zip(items, ref, res[lab]):
                if x[:3] != y[:3]:
                    diffs[(lab, it[0])] += 1
                    if shown < 20:
                        shown += 1
                        print(f"DIFF {labels[0]} vs {lab} {name} {it[0]} len={len(it[2])}: {x[0]} {x[3]!r} | {y[0]} {y[3]!r}")
    print(f"shard={a.shard} cases={len(cases)} wall={time.time() - t0:.0f}s builds={labels}")
    print("inputs: " + " ".join(f"{c}/{s}={N[(c, s)]}" for c, s in sorted(N)))
    print("accepted truncations: " + " ".join(f"{lab}={accepted[lab]}" for lab in labels))
    for lab in labels[1:]:
        print(f"OUTCOME DIFFS {labels[0]} vs {lab}: " + " ".join(
            f"{c}={diffs[(lab, c)]}" for c in ("clean", "trunc", "flip")) + f" total={sum(diffs[(lab, c)] for c in ('clean', 'trunc', 'flip'))}")
    for c, s in sorted(N):
        print(f"TIME {c}/{s}: " + " ".join(f"{lab}={T[lab][(c, s)]:.1f}s" for lab in labels))
    for s in ("small", "big", "all"):
        tot = {lab: sum(v for (c, sz), v in T[lab].items() if s == "all" or sz == s) for lab in labels}
        print(f"TOTAL {s}: " + " ".join(f"{lab}={tot[lab]:.1f}s" for lab in labels))
    print("# COMPLETE", flush=True)


if __name__ == "__main__":
    main()
