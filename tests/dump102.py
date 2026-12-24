"""Throwaway #102 diagnostic (not for merge): dump nested_if sources and decompilations with byte breakdowns."""
import difflib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import stress_r1 as stress
from harness_r3 import Decompiler, check, compile_src
from scale_r3 import Runner

BUILDS = {"v16j": "builds/LuauDecompiler_v16j_verified.luau", "v17": "builds/LuauDecompiler_v17_wip.luau"}
SIZES = (8, 16, 48, 96, 192)
CONFIGS = ((1, 2), (2, 0))
OUT = Path("dump")
OUT.mkdir(exist_ok=True)


def indented(src):
    out, depth = [], 0
    for line in src.splitlines():
        t = line.strip()
        if t == "end":
            depth -= 1
        out.append("\t" * depth + t)
        if t.endswith(" then"):
            depth += 1
    return "\n".join(out) + "\n"


def breakdown(text):
    lines = text.split("\n")
    tabs = sum(len(x) - len(x.lstrip("\t")) for x in lines)
    first = {}
    for x in lines:
        word = x.strip().split(" ", 1)[0].split("(", 1)[0] or "<blank>"
        first[word] = first.get(word, 0) + 1
    depth = max((len(x) - len(x.lstrip("\t")) for x in lines), default=0)
    return {"bytes": len(text.encode()), "tabs": tabs, "content": len(text.encode()) - tabs, "lines": len(lines),
            "maxdepth": depth, "first": dict(sorted(first.items()))}


summary = []
for tag, path in BUILDS.items():
    runner = Runner(Path(path).read_bytes())
    checker = Decompiler(path)
    for n in SIZES:
        src = stress.source_nesting_locals(n)
        ref = indented(src)
        (OUT / f"src_n{n}.luau").write_text(src)
        (OUT / f"src_indented_n{n}.luau").write_text(ref)
        for O, g in CONFIGS:
            bc = compile_src(src, O, g)
            cpu, raw = runner.run(bc)
            text = raw.decode()
            (OUT / f"{tag}_n{n}_O{O}g{g}.lua").write_bytes(raw)
            status, detail, _ = check(checker, src, O, g, bc=bc)
            row = {"build": tag, "n": n, "cfg": f"O{O}g{g}", "cpu": round(cpu, 4), "check": status,
                   **breakdown(text), "ref": breakdown(ref)["bytes"]}
            summary.append(row)
            print(json.dumps(row), flush=True)
            if (O, g) == (1, 2) or n <= 16:
                diff = difflib.unified_diff(ref.splitlines(), text.splitlines(), "source_indented", f"{tag}", lineterm="")
                (OUT / f"diff_{tag}_n{n}_O{O}g{g}.txt").write_text("\n".join(diff) + "\n")
(OUT / "summary.json").write_text(json.dumps(summary, indent=1))
print("# COMPLETE")
