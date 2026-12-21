"""Replay the two sets of recorded differences, not the full suite."""
from collections import Counter
from pathlib import Path
import random
import re
import sys

import harness_r3 as H
from suite_files import suite_text

base, head = sys.argv[sys.argv.index("--") + 1:]
suite = Path("tests/all.luau")
suite.write_text(suite_text(Path("tests")))
sys.argv = ["oracle", base, head, str(suite)]
# Unmodified prefix of equiv_r2 through ref, new = mk(ref_b), mk(new_b).
from replay_oracle import h16, ref, new, offs, mk

assert h16(Path(base).read_bytes()) == "7607710a6b490492"
assert h16(Path(head).read_bytes()) == "fbbbba44613f3382"
assert h16(suite.read_bytes()) == "3f5f63615464c2a7"
assert h16(Path("builds/ac09773.luau").read_bytes()) == "a0483a4f4436621f"
old_head = mk("builds/ac09773.luau")
commits = "c81f75b 9a2968c c272ec7 32b99c7 034f010 158bdb7 991c4fe 7edacb5".split()
history = [mk(f"builds/{sha}.luau") for sha in commits]
commits.append("911918c")

def records(label):
    rows = Path(f"tests/{label}_targets.tsv").read_text().splitlines()
    expected = {}
    for record in rows:
        tag, mode, inp, old, current = record.split()
        expected[tag, int(mode), inp] = (old, current)
    assert len(expected) == len(rows)
    return expected


expected, delta = records("arm"), records("old")
assert len(expected) == 281 and len(delta) == 646


def classify(old, current):
    lines, target = old.split("\n"), current.split("\n")
    closing, kinds, out = [], [], []
    for i, line in enumerate(lines):
        if closing and closing[-1] == i:
            closing.pop()
            continue
        tabs = "\t" * len(closing)
        if not line.startswith(tabs):
            return None
        if len(out) < len(target) and line[len(tabs):] == target[len(out)]:
            out.append(line[len(tabs):])
            continue
        if not i or not re.fullmatch(r"\t+do", line):
            return None
        indent = line[:-2]
        parent = indent[:-1]
        header = lines[i - 1]
        if not re.fullmatch(parent + r"(?:(?:if|elseif) .+ then|else)", header):
            return None
        j = i + 1
        while j < len(lines) and lines[j].startswith(indent + "\t"):
            j += 1
        if j + 1 >= len(lines) or lines[j] != indent + "end":
            return None
        if not re.fullmatch(parent + r"(?:end|elseif .+ then|else)", lines[j + 1]):
            return None
        kinds.append(header.strip().split()[0])
        closing.append(j)
    if closing or not kinds or out != target:
        return None
    return kinds


totals, arms = Counter(), Counter()
seen = set()
attribution = Counter()
baseline_checks = Counter()


def replay(tag, bc, mode, opts):
    key = (tag, mode, h16(bc))
    if (key not in expected and key not in delta) or key in seen:
        return
    seen.add(key)
    a, b = ref(bc, mode, opts), new(bc, mode, opts)
    digest = (h16(repr(a)), h16(repr(b)))
    if key in delta:
        prior = old_head(bc, mode, opts)
        versions = [run(bc, mode, opts) for run in history] + [a]
        hashes = (h16(repr(prior)), digest[1])
        changed = tuple(commits[i] for i in range(1, len(versions)) if versions[i-1] != versions[i])
        before = versions[0]
        old_arm_only = before[0] == prior[0] and before[2:] == prior[2:] and classify(before[1], prior[1])
        if (hashes != delta[key] or (prior != before and not old_arm_only)
                or (key not in expected and a != b) or (before == a and not old_arm_only)):
            print("DELTA_EXCEPTION", key, hashes, delta[key], changed, "old_arm", old_arm_only,
                  "original_main_equal", prior == before, "new_main_equal", b == a, flush=True)
        else:
            kind = "main" if before != a else "tight_wrap_retained"
            if not prior[0] and not b[0] and prior[1] == b[1] and prior[2:] != b[2:]:
                kind = "previous_result_metadata"
            attribution[changed] += 1
            baseline_checks[kind] += 1
            print("DELTA", *key, *hashes, kind, *changed, "old_arm", old_arm_only, "new_arm", key in expected, flush=True)
    if key not in expected:
        return
    metadata = a[0] == b[0] and a[2:] == b[2:]
    kinds = classify(a[1], b[1])
    if digest != expected[key] or not metadata or not kinds:
        print("UNCLASSIFIED", key, "hashes", digest, "expected", expected[key],
              "metadata", metadata, "wraps", kinds)
        import difflib
        for line in list(difflib.unified_diff(a[1].splitlines(), b[1].splitlines(), n=1))[:16]:
            print(repr(line[:180]))
        return
    totals[(tag.rsplit("/", 1)[1], mode)] += 1
    arms.update(kinds)
    print("MATCH", *key, *digest, "metadata=same", "whole_arm_dedent", *kinds, flush=True)


cases = H.load_cases(suite)
tags = {tag for tag, _, _ in expected.keys() | delta.keys()}
names = {tag.split("/")[0] for tag in tags}
import fuzz_r3b
cases.extend((name, fuzz_r3b.gen(int(name.split("_")[1]))) for name in sorted(names) if name.startswith("fuzz3_"))
for shard in range(8):
    rng = random.Random(7)
    for name, src in cases[shard::8]:
        allowed, opts = H.case_directives(src)
        if name in names:
            for opt, debug in H.CONFIGS:
                tag = f"{name}/O{opt}g{debug}"
                if tag + "/plain" not in tags and tag + "/roblox" not in tags:
                    continue
                bc = H.compile_src(src, opt, debug)
                for m in (0, 1, 2):
                    replay(tag + "/plain", bc, m, opts)
                encoded = H.roblox_encode(bc, offs(bc))
                for m in (0, 1):
                    replay(tag + "/roblox", encoded, m, opts)
        if "normal" not in allowed or name.startswith("fuzz"):
            continue
        bc = H.compile_src(src, 1, 1)
        if bc[:1] == b"\x00":
            continue
        for _ in range(30):
            cutoff = rng.randrange(1, len(bc))
            if name in names:
                replay(name + "/trunc", bc[:cutoff], 0, opts)
            b = bytearray(bc)
            for _ in range(rng.randint(1, 4)):
                b[rng.randrange(1, len(b))] = rng.randrange(256)
            if name in names:
                replay(name + "/corrupt", bytes(b), 0, opts)

print("RESULT", len(expected), "expected", len(seen & expected.keys()), "replayed",
      sum(totals.values()), "hashes_metadata_whole_arm_dedent", totals, arms)
for missing in (expected.keys() | delta.keys()) - seen:
    print("MISSING", missing)
print("OLD_HEAD", sum(attribution.values()), "of", len(delta), "attributed", attribution, baseline_checks)
print(f"{sum(totals.values())}/{len(expected)} arm-wrap-only", flush=True)
