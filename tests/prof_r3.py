"""Rank phases and exclusive function hotspots on the speed corpus, not a speed gate."""
import argparse
from pathlib import Path
import re
from statistics import median

from cpugate_r1 import Runner, make_corpus


WRAPPER = """
local __T, __C, __child, __sp = {}, {}, {}, 0
local function __W(n, f)
    return function(...)
        __sp += 1
        local my = __sp
        __child[my] = 0
        local t = os.clock()
        local r = table.pack(pcall(f, ...))
        local elapsed = os.clock() - t
        __sp = my - 1
        if __sp > 0 then __child[__sp] += elapsed end
        __T[n] = (__T[n] or 0) + elapsed - __child[my]
        __C[n] = (__C[n] or 0) + 1
        if not r[1] then error(r[2], 0) end
        return table.unpack(r, 2, r.n)
    end
end
Decompiler.__T, Decompiler.__C = __T, __C
"""


def instrument(source):
    # Bundled definitions can share a line with cached locals or a do/end
    # block. Also match public methods and simplify inside an indented block.
    header = "local Decompiler = {}"
    if header not in source:
        raise ValueError("missing Decompiler declaration")
    definition = re.compile(
        r"^(\t(?=function Printer:|simplify = function)|)"
        r"(?:local \w+(?:, \w+)* )?(?:do --\[\[[^\n]*?\]\] )?"
        r"(?:(?:local )?function ([\w.:]+)|([\w.]+) = function)\("
        r".*?^\1end\b", re.M | re.S)

    def wrap(match):
        name = (match[2] or match[3]).replace(":", ".")
        return f"{match[0]}\n{name} = __W('{name}', {name})\n"

    return definition.sub(wrap, source).replace(header, header + WRAPPER, 1)


MEASURE = """
local chunks, wrapped = ...
local times
if wrapped then
    times = DEC.__T
    table.clear(times)
    table.clear(DEC.__C)
else
    times = DEC._profile(true)
end
local failures, firstFailure = 0, nil
collectgarbage("collect")
local start = os.clock()
for i = 1, #chunks do
    local ok, source, detail = pcall(DEC.decompile, chunks[i], {header = false})
    if not ok or type(source) ~= "string" then
        failures += 1
        if not firstFailure then
            firstFailure = "chunk " .. i .. ": " .. tostring(detail or source)
        end
    end
end
local total = os.clock() - start
if not wrapped then
    DEC._profile(false)
    local rest = total
    for _, v in times do rest -= v end
    times["print+rest"] = rest
end
if failures > 0 then
    error(string.format("%d/%d decompiles failed; first failure at %s", failures, #chunks, firstFailure))
end
local rows = {}
for name, value in times do
    table.insert(rows, name .. " " .. value .. " " .. (wrapped and DEC.__C[name] or 0))
end
return table.concat(rows, "\\n")
"""


def measure(runner, wrapped, count):
    result = runner.measure(runner.chunks, wrapped)[0]
    text = result.as_bytes().decode() if hasattr(result, "as_bytes") else str(result)
    rows = {name: (float(t), int(c)) for name, t, c in map(str.split, text.splitlines())}
    if wrapped and rows.get("Decompiler.decompile", (0, 0))[1] != count:
        raise ValueError("incomplete decompile instrumentation")
    return rows


def profile(sources, corpus, reps, wrapped):
    runners = []
    for source in sources:
        runner = Runner((instrument(source) if wrapped else source).encode(), corpus)
        runner.measure = runner.vm.load_chunk(MEASURE)
        measure(runner, wrapped, len(corpus))
        runners.append(runner)
    samples = [[] for _ in runners]
    for k in range(reps):
        order = list(range(len(runners)))
        offset = k % len(order)
        order = order[offset:] + order[:offset]
        for i in reversed(order) if k % 2 else order:
            samples[i].append(measure(runners[i], wrapped, len(corpus)))

    print("Exclusive functions (instrumented; ranking only)" if wrapped else "Passes (unwrapped)")
    names = {name for series in samples for row in series for name in row}
    if len(samples) == 1:
        for name in sorted(names, key=lambda n: median(r.get(n, (0, 0))[0] for r in samples[0]),
                           reverse=True)[:25]:
            print(f"{name:36} {median(r.get(name, (0, 0))[0] for r in samples[0])*1000:9.2f} ms")
        return
    print("Change as % of base total; copy-base noise; median calls base -> candidate")
    ranked = []
    for name in names:
        changes, noise = [], []
        for a, b, c in zip(*samples):
            total = sum(t for t, _ in a.values()) + sum(t for t, _ in b.values())
            if total <= 0:
                raise ValueError("cannot scale profile: non-positive combined base time")
            scale = 200 / total
            x, y, z = (r.get(name, (0, 0))[0] for r in (a, b, c))
            changes.append((z - (x + y) / 2) * scale)
            noise.append((y - x) * scale)
        calls = [median(r.get(name, (0, 0))[1] for r in series) for series in samples]
        ranked.append((median(changes), name, median(noise), calls))
    for change, name, noise, calls in sorted(ranked, reverse=True):
        counts = f" {calls[0]:8g} -> {calls[2]:8g}" if wrapped else ""
        print(f"{name:36} {change:+8.3f}% {noise:+8.3f}%{counts}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--reps", type=int, default=5)
    parser.add_argument("--frozen", type=Path, default=Path(__file__).resolve().parent / "frozen/v16j3_suite")
    parser.add_argument("--fuzz", type=int, default=40)
    args = parser.parse_args()
    if args.reps < 1 or args.fuzz < 0:
        parser.error("reps must be positive and fuzz must be non-negative")
    corpus, digest = make_corpus(args.frozen, args.fuzz)
    print(f"base={args.base} candidate={args.candidate} reps={args.reps} "
          f"chunks={len(corpus)} corpus_sha256={digest}", flush=True)
    sources = [args.base.read_text()]
    if args.candidate:
        sources.extend([sources[0], args.candidate.read_text()])
    for wrapped in (False, True):
        profile(sources, corpus, args.reps, wrapped)


def probe_nested_if():
    import sys
    from collections import defaultdict
    from itertools import groupby
    from unittest.mock import mock_open, patch
    from harness_r3 import Decompiler, run_program
    from scale_r3 import FAMILIES

    base, candidate = sys.argv[sys.argv.index("--") + 1:]
    builds = {"v16j": Decompiler(base), "v17": Decompiler(candidate)}
    source = Path(candidate).read_text()
    anchor = "local WRAP_LIMIT, WRAP_CHUNK = 120, 80"
    assert source.count(anchor) == 1
    diagnostic = source.replace(anchor, anchor.replace("120", "200"))
    with patch("builtins.open", mock_open(read_data=diagnostic)):
        builds["wrap200"] = Decompiler(candidate)

    def inspect(text):
        lines = text.splitlines()
        depths = [len(line) - len(line.lstrip("\t")) for line in lines]
        body = [line.strip() for line in lines]
        names = sum(s.partition("=")[0].count(",") + 1 for s in body if s.startswith("local "))
        size, tabs = len(text.encode()), sum(depths)
        counts = (size, tabs, size - tabs, len(lines), names,
                  sum(s.startswith("local ") for s in body), sum(s.startswith("if ") for s in body),
                  body.count("do"), body.count("end"), text.count("state machine"),
                  body.count("while true do"), max(depths))
        levels, wraps, unwrapped = defaultdict(list), set(), []
        for depth, line, s in zip(depths, lines, body):
            if s == "do":
                wraps.add(depth)
            elif s == "end" and depth in wraps:
                wraps.remove(depth)
            else:
                logical = depth - len(wraps)
                levels[logical].append(s.split()[0] if s else "blank")
                unwrapped.append(line[len(wraps):])
        groups = []
        for signature, items in groupby(sorted(levels), key=lambda i: levels[i]):
            indices = list(items)
            groups.append(f"{indices[0]}..{indices[-1]}:{','.join(signature)}")
        return counts, "\n".join(unwrapped), " ".join(groups)

    full = (48, 96, 128, 160, 192)
    outputs = []
    print("nested_if normal O1g2 header=false", base, candidate)
    print("n build bytes tabs nonindent lines locals local_stmts if do end dispatch loops peak "
          "errors recompiled trace_match same_as_v16j same_as_v17")
    for n in sorted((*full, *range(115, 125))):
        ran, original, bc = run_program(FAMILIES["nested_if"].source(n), 1, 2)
        if not ran or "=> ERROR:" in original:
            print(n, "ORIGINAL FAILED", repr(original))
            continue
        results = {}
        for label, dec in builds.items():
            ok, text, errors = dec.decompile(bc)
            if not ok:
                print(n, label, "DECOMPILE FAILED", errors, repr(text))
                continue
            ran, trace, rebuilt = run_program(text, 1, 2)
            counts, plain, levels = inspect(text)
            results[label] = (text, counts, plain, levels)
            match = ran and trace == original
            print(n, label, *counts, errors, rebuilt[:1] != b"\0", match,
                  text == results["v16j"][0] if "v16j" in results else "-",
                  text == results["v17"][0] if "v17" in results else "-")
            if not match:
                print(n, label, "MISMATCH", repr(original), repr(trace))
            if label == "v17" and n in full:
                outputs.append((n, original, text))
        if "v17" in results and "wrap200" in results:
            text, counts, plain, levels = results["v17"]
            other, alt, _, _ = results["wrap200"]
            delta = [a - b for a, b in zip(counts, alt)]
            print(n, "delta bytes/tabs/nonindent/lines", *delta[:4],
                  "only_wraps", plain == other.rstrip("\n"), "logical_levels", levels)
    for n, original, text in outputs:
        print(f"\n--- v17 nested_if n={n} original={original!r} ---")
        print(text, end="" if text.endswith("\n") else "\n")


if __name__ == "__main__":
    probe_nested_if()
