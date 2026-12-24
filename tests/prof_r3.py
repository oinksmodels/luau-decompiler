"""Replay only the recorded differences of the eight shards of run 51583781589."""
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
from replay_oracle import h16, ref, new, offs

assert h16(Path(base).read_bytes()) == "1dedac232e9695e7"
assert h16(Path(head).read_bytes()) == "86b003bdf0bf12d2"
assert h16(suite.read_bytes()) == "ee0fd173385eb85e"

expected = {}
for record in Path("tests/arm_targets.tsv").read_text().splitlines():
    tag, mode, inp, old, current = record.split()
    expected[tag, int(mode), inp] = (old, current)
assert len(expected) == 654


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


def replay(tag, bc, mode, opts):
    key = (tag, mode, h16(bc))
    if key not in expected or key in seen:
        return
    seen.add(key)
    a, b = ref(bc, mode, opts), new(bc, mode, opts)
    digest = (h16(repr(a)), h16(repr(b)))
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
import fuzz_r3b
cases.append(("fuzz3_90", fuzz_r3b.gen(90)))
names = {tag.split("/")[0] for tag, _, _ in expected}
for shard in range(8):
    rng = random.Random(7)
    for name, src in cases[shard::8]:
        allowed, opts = H.case_directives(src)
        if name in names:
            for opt, debug in H.CONFIGS:
                tag = f"{name}/O{opt}g{debug}"
                if (tag + "/plain") not in {k[0] for k in expected}:
                    continue
                bc = H.compile_src(src, opt, debug)
                replay(tag + "/plain", bc, 0, opts)
                replay(tag + "/plain", bc, 2, opts)
                replay(tag + "/roblox", H.roblox_encode(bc, offs(bc)), 0, opts)
        if "normal" not in allowed or name.startswith("fuzz"):
            continue
        bc = H.compile_src(src, 1, 1)
        if bc[:1] == b"\x00":
            continue
        for _ in range(30):
            rng.randrange(1, len(bc))
            b = bytearray(bc)
            for _ in range(rng.randint(1, 4)):
                b[rng.randrange(1, len(b))] = rng.randrange(256)
            if name in names:
                replay(name + "/corrupt", bytes(b), 0, opts)

print("RESULT", len(expected), "expected", len(seen), "replayed",
      sum(totals.values()), "hashes_metadata_whole_arm_dedent", totals, arms)
for missing in expected.keys() - seen:
    print("MISSING", missing)
print(f"{sum(totals.values())}/{len(expected)} arm-wrap-only", flush=True)
