import sys
sys.path.insert(0, "tests")
import harness_r3 as H
cases = H.load_cases("tests/tmp257/cases.luau")
d = H.Decompiler("builds/LuauDecompiler_v17_wip.luau")
for name, src in cases:
    for O, g in H.CONFIGS:
        st, det, text = H.check(d, src, O, g)
        print(f"{name} O{O}g{g} {st} {det[:150]}")
    st, det, text = H.check(d, src, 2, 2)
    print(f"########## {name} fixed O2g2\n{text}")
print("# DONE")
