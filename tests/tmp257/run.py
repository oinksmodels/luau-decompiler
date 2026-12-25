import sys
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3
cases = list(H.load_cases("tests/tmp257/cases.luau")) + [("fuzz3_67", F3.gen(67))]
d = H.Decompiler("builds/LuauDecompiler_v17_wip.luau")
m = H.Decompiler("builds/main257.luau")
for name, src in cases:
    for O, g in H.CONFIGS:
        st, det, text = H.check(d, src, O, g)
        _, tm, _ = m.decompile(H.compile_src(src, O, g))
        print(f"{name} O{O}g{g} {st} sm_new={(text or '').count('state machine')} sm_main={tm.count('state machine')} same_as_main={(text or '').strip() == tm.strip()} {det[:120]}")
print("# DONE")
