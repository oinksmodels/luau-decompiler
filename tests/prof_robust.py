"""Scratch profiler: one robust_r2 shard's work for several builds in one process (same inputs, interleaved per case).
prof_robust.py --shard K/N [--stride S] [--wstride W] [--old-cases FILE] LABEL=BUILD ...
Truncation points are robust_r2's, sampled every S-th (offset by case index); corruptions replay robust_r2's rng
exactly. Times are in-VM os.clock around DEC.decompile. A second pass wraps every bundle function (prof_r3.instrument)
at stride W for exclusive per-function times.
"""
import argparse, random, re, sys, time
from collections import defaultdict
import pluau, harness_r3 as H
from prof_r3 import instrument

HOOKS = [
    (r"^(local function decompileOnce\([^\n]*\)\n)", r"\1\t__N.once += 1\n", True),
    (r"^(local function analyzeProto\(chunk, p\)\n)", r"\1\t__N.analyze += 1\n", True),
    (r"^(\t\tlocal saved = table\.clone\(p\)\n)", r"\t\t__N.unthread += 1 local __ut = os.clock()\n\1", False),
    (r"^(\t\tlocal ok = pcall\(analyzeProto, chunk, p\)\n)", r"\1\t\t__N.unthreadT += os.clock() - __ut\n", False),
    (r"^(\t\tif not ok or \(p\.structErrors or 0\) > 0 then\n)", r"\1\t\t\t__N.unthreadFail += 1\n", False),
    (r"^(\t\t\t\touterSkip\.noTailGuards\[id\] = true\n)", r"\1\t\t\t\t__N.tailGuard += 1\n", False),
]
COUNTERS = ("once", "analyze", "unthread", "unthreadT", "unthreadFail", "tailGuard")

RUN = """local bc, forced, ctor, deinline = ...
local o = {header=false, vectorCtor=ctor, deinline=deinline}
if forced then o.forceDispatch = true end
local n0, a0 = __N.once, __N.analyze
local t = os.clock()
local ok, r = pcall(DEC.decompile, bc, o)
t = os.clock() - t
return ok, type(r), t, __N.once - n0, __N.analyze - a0, string.sub(tostring(r), 1, 48)"""


def hook(src, label):
    for pat, rep, required in HOOKS:
        src, n = re.subn(pat, rep, src, count=1, flags=re.M)
        if n == 0 and required:
            raise ValueError(f"{label}: missing hook {pat}")
    return src


class Build:
    def __init__(self, label, src, wrapped):
        self.label, self.L = label, pluau.Lua()
        n = self.L.create_table()
        for c in COUNTERS:
            n.set(c, 0)
        self.L.globals().set("__N", n)
        self.N = n
        code = instrument(hook(src, label)) if wrapped else hook(src, label)
        self.dec = self.L.load_chunk(code, name="=dec")()[0]
        self.L.globals().set("DEC", self.dec)
        self.f = self.L.load_chunk(RUN)
        self.prof = None if wrapped else self.L.load_chunk("return DEC._profile(true)")()[0]

    def run(self, bc, forced, opts):
        ok, ty, t, once, ana, msg = self.f(self.L.create_string(bc), forced, *opts)
        msg = msg.as_bytes().decode(errors="replace") if hasattr(msg, "as_bytes") else str(msg)
        return ok, ty, t, once, ana, msg


def kind(msg):
    return re.sub(r"\d+", "N", msg)[:40]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="2/24")
    ap.add_argument("--stride", type=int, default=3)
    ap.add_argument("--wstride", type=int, default=40)
    ap.add_argument("--suite", default="all.luau")
    ap.add_argument("--old-cases", default=None)
    ap.add_argument("--nflip", type=int, default=300)
    ap.add_argument("--big", type=int, default=0)
    ap.add_argument("builds", nargs="+")
    a = ap.parse_args()
    shard_k, shard_n = map(int, a.shard.split("/"))
    specs = [b.split("=", 1) for b in a.builds]
    srcs = {lab: open(p).read() for lab, p in specs}
    labels = [lab for lab, _ in specs]
    old = set(open(a.old_cases).read().split("\n")) if a.old_cases else None
    _k, offs = H.code_offsets(srcs[labels[-1]])
    cases = [c for i, c in enumerate(H.load_cases(a.suite)) if i % shard_n == shard_k]
    print(f"shard={a.shard} cases={len(cases)} stride={a.stride} wstride={a.wstride} builds={labels}", flush=True)

    # Build every input once, replaying robust_r2's rng.
    FULL, EDGE = 4096, 2048
    rng = random.Random(1234)
    work = []  # (case, isold, [(cat, bc, forced, opts, size)])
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
                items.append(("clean", v, forced, len(v), 1))
                vlen = len(v)
                pts = list(range(1, vlen)) if vlen <= FULL else sorted(
                    set(range(1, EDGE)) | set(range(vlen - EDGE, vlen)) | set(range(EDGE, vlen - EDGE, 7)))
                for n in pts[ci % a.stride::a.stride]:
                    items.append(("trunc", v[:n], forced, vlen, a.stride))
            fi, ff = variants[0]
            for _ in range(a.nflip // 10):
                b = bytearray(fi)
                for _ in range(rng.randint(1, 4)):
                    b[rng.randrange(1, len(b))] = rng.randrange(256)
                items.append(("flip", bytes(b), ff, len(fi), 1))
        if a.big and any(it[3] > a.big for it in items):
            print(f"EXCLUDED (variant > {a.big} bytes): {name} max={max(it[3] for it in items)}", flush=True)
            continue
        work.append((name, old is None or name in old, opts, items))

    builds = [Build(lab, srcs[lab], False) for lab in labels]
    # tot[label][(cat, sub)] = [count, time, once, analyze]; sub: old/new case and parse-only/analyzed
    tot = {lab: defaultdict(lambda: [0, 0.0, 0, 0]) for lab in labels}
    percase = {lab: defaultdict(float) for lab in labels}
    kinds = {lab: defaultdict(lambda: [0, 0.0]) for lab in labels}
    outcome_diff = 0
    t0 = time.time()
    for wi, (name, isold, opts, items) in enumerate(work):
        order = builds[wi % len(builds):] + builds[:wi % len(builds)]
        res = {}
        for b in order:
            out = []
            for cat, bc, forced, size, w in items:
                ok, ty, t, once, ana, msg = b.run(bc, forced, opts)
                stage = "analyzed" if ana > 0 else "parse"
                for key in ((cat, "all"), (cat, "old" if isold else "new"), (cat, stage)):
                    r = tot[b.label][key]
                    r[0] += w; r[1] += t * w; r[2] += once * w; r[3] += ana * w
                percase[b.label][(name, cat)] += t * w
                if cat != "clean" and not ok:
                    k = kinds[b.label][(cat, stage, kind(msg))]
                    k[0] += w; k[1] += t * w
                out.append((ok, ty))
            res[b.label] = out
        ref = res[labels[-1]]
        for lab in labels[:-1]:
            if lab.startswith("L"):
                outcome_diff += sum(1 for x, y, it in zip(res[lab], ref, items) if it[0] != "clean" and x[0] != y[0])
        if wi % 10 == 0:
            print(f"  case {wi}/{len(work)} {time.time() - t0:.0f}s", flush=True)
    print(f"\nPASS 1 (unwrapped) wall {time.time() - t0:.0f}s; accept/error outcome differences between L builds: "
          f"{outcome_diff}")

    print("\n== Totals (seconds, scaled by stride; once/ana = decompileOnce / analyzeProto calls per decompile)")
    keys = sorted({k for lab in labels for k in tot[lab]})
    print(f"{'category':22}" + "".join(f"{lab:>34}" for lab in labels))
    for k in keys:
        row = f"{k[0] + '/' + k[1]:22}"
        for lab in labels:
            c, t, o, an = tot[lab][k]
            row += f"   n={c:8d} {t:8.1f}s {o / max(c, 1):5.2f} {an / max(c, 1):6.2f}"
        print(row)
    tl = {lab: sum(v[1] for k, v in tot[lab].items() if k[1] == "all") for lab in labels}
    print("\n== TOTAL (trunc+flip+clean) " + "  ".join(f"{lab}={tl[lab]:.1f}s" for lab in labels)
          + "  " + "  ".join(f"{lab}/{labels[1]}={tl[lab] / tl[labels[1]]:.4f}" for lab in labels if len(labels) > 1))
    print("\n== Counters")
    for b in builds:
        print(b.label, {c: round(b.N.get(c), 3) for c in COUNTERS})
    print("\n== Phases (analyzeProto laps, seconds, unscaled)")
    for b in builds:
        p = {}
        for k, v in b.prof:
            p[str(k)] = round(v, 2)
        print(b.label, p)

    print("\n== Error kinds (count, seconds; scaled)")
    allk = sorted({k for lab in labels for k in kinds[lab]}, key=lambda k: -kinds[labels[-1]][k][1])
    for k in allk[:25]:
        print(f"{k[0]:5} {k[1]:8} {k[2]:42}" + "".join(
            f"  {lab}:{kinds[lab][k][0]:7d} {kinds[lab][k][1]:7.1f}s" for lab in labels))

    print("\n== Top cases by truncation time of the last build (seconds, scaled)")
    sizes = {name: max((it[3] for it in items), default=0) for name, _o, _p, items in work}
    isold = {name: o for name, o, _p, _i in work}
    names = sorted(sizes, key=lambda n: -percase[labels[-1]][(n, "trunc")])
    for n in names[:30]:
        print(f"{n[:44]:44} {'old' if isold[n] else 'NEW'} size={sizes[n]:6d}" + "".join(
            f"  {lab}:{percase[lab][(n, 'trunc')]:7.1f}" for lab in labels))
    print("\n== Top cases by (last - first L build) truncation+flip delta")
    la = [lab for lab in labels if lab.startswith("L")]
    if len(la) >= 2:
        d = lambda n: sum(percase[la[-1]][(n, c)] - percase[la[0]][(n, c)] for c in ("trunc", "flip", "clean"))
        for n in sorted(sizes, key=lambda n: -d(n))[:20]:
            print(f"{n[:44]:44} {'old' if isold[n] else 'NEW'} size={sizes[n]:6d} delta={d(n):7.2f}s")
    sys.stdout.flush()

    # Pass 2: wrapped, coarser sample.
    if a.wstride <= 0:
        return
    t1 = time.time()
    wb = []
    for lab in labels:
        try:
            wb.append(Build(lab, srcs[lab], True))
        except Exception as e:
            print("wrap failed", lab, e)
    for wi, (name, isold_, opts, items) in enumerate(work):
        step = max(a.wstride // a.stride, 1)
        sel = [it for j, it in enumerate(items) if it[0] == "clean" or j % (step if it[0] == "trunc" else 4) == 0]
        for b in wb[wi % len(wb):] + wb[:wi % len(wb)]:
            for cat, bc, forced, size, w in sel:
                b.run(bc, forced, opts)
    print(f"\nPASS 2 (wrapped, trunc stride ~{a.wstride}) wall {time.time() - t1:.0f}s")
    rows = {}
    for b in wb:
        T, C = b.dec.get("__T"), b.dec.get("__C")
        rows[b.label] = ({str(k): v for k, v in T}, {str(k): v for k, v in C})
    labs = [b.label for b in wb]
    names = {n for lab in labs for n in rows[lab][0]}
    first, last = labs[0], labs[-1]
    if len(labs) >= 2:
        first = [l for l in labs if l.startswith("L")][0]
    print(f"Exclusive seconds; sorted by {last} - {first}")
    for n in sorted(names, key=lambda n: -(rows[last][0].get(n, 0) - rows[first][0].get(n, 0)))[:40]:
        print(f"{n[:40]:40}" + "".join(
            f"  {lab}:{rows[lab][0].get(n, 0):8.2f}s {int(rows[lab][1].get(n, 0)):9d}" for lab in labs))


if __name__ == "__main__":
    main()
