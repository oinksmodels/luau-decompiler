"""Scratch only: paired stable-vs-candidate profile of single scaling chunks (absolute ms per decompile)."""
import sys
import hashlib
import subprocess
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cpugate_r1 import Runner
from harness_r3 import compile_src
from prof_r3 import instrument, MEASURE


def returns(n):
    return "local x = ...\n" + "".join(f"if x == {i} then return {i} end\n" for i in range(n)) + "return -1"


def elseif_locals(n):
    arms = [f"x == {i} then local y = f(x) r = y + y" for i in range(n)]
    return "local x, f = ...\nlocal r = 0\nif " + "\nelseif ".join(arms) + "\nend\nreturn r"


from scale_r3 import dn
CASES = [("dn", dn, 32), ("dn", dn, 16)]


def rows(runner, wrapped):
    result = runner.measure(runner.chunks, wrapped)[0]
    text = result.as_bytes().decode() if hasattr(result, "as_bytes") else str(result)
    out = {}
    for line in text.splitlines():
        name, t, c = line.split()
        out[name] = (float(t), int(c))
    return out


def run_case(sources, bc, copies, reps, wrapped):
    runners = []
    for s in sources:
        # Each nested closure would otherwise add many C frames via pcall.
        code = instrument(s).replace("table.pack(pcall(f, ...))", "table.pack(true, f(...))") if wrapped else s
        r = Runner(code.encode(), [bc] * copies)
        r.measure = r.vm.load_chunk(MEASURE)
        rows(r, wrapped)
        runners.append(r)
    samples = [[] for _ in runners]
    for k in range(reps):
        order = list(range(len(runners)))
        off = k % len(order)
        order = order[off:] + order[:off]
        for i in (reversed(order) if k % 2 else order):
            samples[i].append(rows(runners[i], wrapped))
    names = {n for s in samples for r in s for n in r}
    out = []
    for name in names:
        per = [[r.get(name, (0, 0))[0] * 1000 / copies for r in s] for s in samples]
        change = median(z - (x + y) / 2 for x, y, z in zip(*per))
        noise = median(y - x for x, y, z in zip(*per))
        calls = [median(r.get(name, (0, 0))[1] for r in s) / copies for s in samples]
        out.append((change, name, median(per[0]), median(per[2]), noise, calls))
    totals = [[sum(t for t, _ in r.values()) * 1000 / copies for r in s] for s in samples]
    total = (median(totals[0]), median(totals[2]), median(z / ((x + y) / 2) for x, y, z in zip(*totals)))
    if wrapped:
        assert all(row["Decompiler.decompile"][1] == copies for group in samples for row in group)
    return sorted(out, reverse=True), total


def main():
    base, cand = sys.argv[1:3]
    def read(ref):
        if len(ref) != 40 or not all(c in "0123456789abcdef" for c in ref):
            raise ValueError(ref)
        subprocess.run(["git","fetch","--no-tags","origin",ref], check=True)
        source = subprocess.check_output(["git","show",ref + ":builds/LuauDecompiler_v17_wip.luau"])
        print(ref, hashlib.sha256(source).hexdigest(), flush=True)
        return source.decode()
    sources = [read(base)]
    sources += [sources[0], read(cand)]
    for name, gen, n in CASES:
        for o, g in ((1, 2),):
            bc = compile_src(gen(n), o, g)
            copies = 24
            for wrapped, reps in ((False, 15), (True, 9)):
                table, (tb, tc, q) = run_case(sources, bc, copies, reps, wrapped)
                kind = "functions (exclusive, instrumented)" if wrapped else "passes"
                print(f"=== {name} n={n} O{o}g{g} bc={len(bc)} {kind}: base {tb:.2f} ms cand {tc:.2f} ms q {q:.4f}"
                      f" (per arm {(tc - tb) * 1000 / n:+.2f} us)", flush=True)
                print(f"{'name':36} {'base ms':>9} {'cand ms':>9} {'chg ms':>8} {'us/arm':>8} {'noise':>7}  calls b -> c")
                for change, fn, b, c, noise, calls in table:
                    print(f"{fn:36} {b:9.3f} {c:9.3f} {change:+8.3f} {change * 1000 / n:+8.2f} {noise:+7.3f}"
                          f"  {calls[0]:9.1f} -> {calls[2]:9.1f}")
                if wrapped:
                    print("  ... most negative:")
                    for change, fn, b, c, noise, calls in table[-8:]:
                        print(f"{fn:36} {b:9.3f} {c:9.3f} {change:+8.3f} {change * 1000 / n:+8.2f} {noise:+7.3f}"
                              f"  {calls[0]:9.1f} -> {calls[2]:9.1f}")


if __name__ == "__main__":
    main()
