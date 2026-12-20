"""Scratch only: absolute fix-f timer/counter breakdown and per-chunk cost ranking on the speed corpus."""
import sys
from pathlib import Path

from cpugate_r1 import Runner, make_corpus

LUA = """
local chunks, reps = ...
local acc, cnt, per = {}, {}, {}
local total = 0
local KEYS = { "bytes.body", "n.sites", "n.vars" }
for rep = 0, reps do
    local P = DEC._profile(true)
    local C = {}
    DEC.FXC = C
    collectgarbage("collect")
    local t0 = os.clock()
    for i = 1, #chunks do
        local before = 0
        for k, v in P do if string.sub(k, 1, 3) == "fx." then before += v end end
        local c0 = {}
        for _, k in KEYS do c0[k] = C[k] or 0 end
        local s = os.clock()
        DEC.decompile(chunks[i], {header = false})
        local dt = os.clock() - s
        local fx = 0
        for k, v in P do if string.sub(k, 1, 3) == "fx." then fx += v end end
        if rep > 0 then
            local r = per[i] or { t = 0, fx = 0 }
            r.t += dt
            r.fx += fx - before
            for _, k in KEYS do r[k] = (C[k] or 0) - c0[k] end
            per[i] = r
        end
    end
    local dt = os.clock() - t0
    DEC._profile(false)
    if rep > 0 then
        total += dt
        for k, v in P do acc[k] = (acc[k] or 0) + v end
        for k, v in C do cnt[k] = (cnt[k] or 0) + v end
    end
end
local rows = { "TOTAL " .. total / reps }
for k, v in acc do table.insert(rows, "T " .. k .. " " .. v / reps) end
for k, v in cnt do table.insert(rows, "C " .. k .. " " .. v / reps) end
for i, r in per do
    table.insert(rows, ("K %d %.9f %.9f %d %d %d %d"):format(i, r.t / reps, r.fx / reps, #chunks[i],
        r["bytes.body"] or 0, r["n.sites"] or 0, r["n.vars"] or 0))
end
return table.concat(rows, "\\n")
"""


def run(path, corpus, reps):
    runner = Runner(Path(path).read_bytes(), corpus)
    text = runner.vm.load_chunk(LUA)(runner.chunks, reps)[0]
    text = text.as_bytes().decode() if hasattr(text, "as_bytes") else str(text)
    total, times, counts, per = 0.0, {}, {}, {}
    for line in text.splitlines():
        f = line.split()
        if f[0] == "TOTAL":
            total = float(f[1])
        elif f[0] == "T":
            times[f[1]] = float(f[2])
        elif f[0] == "C":
            counts[f[1]] = float(f[2])
        else:
            per[int(f[1])] = (float(f[2]), float(f[3]), int(f[4]), int(f[5]), int(f[6]), int(f[7]))
    return total, times, counts, per


def main():
    corpus, digest = make_corpus(Path(__file__).resolve().parent / "frozen/v16j3_suite", 40)
    print(f"chunks={len(corpus)} corpus_sha256={digest}")
    instrumented, full, off = sys.argv[1:4]
    total, times, counts, per = run(instrumented, corpus, 5)
    print(f"== instrumented {instrumented}: {total * 1000:.1f} ms per corpus pass")
    for k, v in sorted(times.items(), key=lambda kv: -kv[1]):
        print(f"T {k:24} {v * 1000:9.2f} ms {100 * v / total:7.3f}%")
    for k, v in sorted(counts.items()):
        print(f"C {k:24} {v:14.0f}")
    # per-chunk counters of the instrumented build, for the hottest chunks
    totals = {}
    for name, path in (("full", full), ("off", off), ("full2", full), ("off2", off)):
        t, _, _, p = run(path, corpus, 4)
        totals.setdefault(name[:4] if name.startswith("full") else name[:3], []).append((t, p))
        print(f"== {name} {path}: {t * 1000:.1f} ms per corpus pass")
    full_per = {i: sum(r[1][i][0] for r in totals["full"]) / 2 for i in per}
    off_per = {i: sum(r[1][i][0] for r in totals["off"]) / 2 for i in per}
    rows = sorted(((full_per[i] - off_per[i], i) for i in per), reverse=True)
    delta = sum(d for d, _ in rows)
    print(f"sum of per-chunk (full - off) = {delta * 1000:.2f} ms")
    print("top chunks: delta_ms full_ms instr_fx_ms bc_bytes body_bytes sites vars index")
    acc = 0.0
    for d, i in rows[:25]:
        acc += d
        t, fx, n, b, s, v = per[i]
        print(f"K {d * 1000:8.2f} {full_per[i] * 1000:8.2f} {fx * 1000:8.2f} {n:7d} {b:8d} {s:5d} {v:5d} {i:4d}")
    print(f"top-25 share {acc * 1000:.2f} ms of {delta * 1000:.2f} ms")
    big = sorted(per.items(), key=lambda kv: -kv[1][3])[:10]
    print("largest bodies: index body_bytes sites vars full_ms delta_ms")
    for i, r in big:
        print(f"B {i:4d} {r[3]:8d} {r[4]:5d} {r[5]:5d} {full_per[i] * 1000:8.2f} {(full_per[i] - off_per[i]) * 1000:8.2f}")


if __name__ == "__main__":
    main()
