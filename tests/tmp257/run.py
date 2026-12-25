import sys
sys.path.insert(0, "tests")
import harness_r3 as H
cases = H.load_cases("tests/tmp257/cases.luau")
for name, src in cases:
    print(f"########## SOURCE {name}\n{src}")
    for path in ("builds/LuauDecompiler_v17_wip.luau", "builds/LuauDecompiler_v16j_verified.luau"):
        d = H.Decompiler(path)
        for O, g in ((2, 2), (2, 1)):
            st, det, text = H.check(d, src, O, g)
            print(f"########## {name} {path} O{O}g{g} {st} {det[:200]}\n{text}")
print("# DONE")
