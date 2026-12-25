import sys, difflib
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3
src = F3.gen(67)
bc = H.compile_src(src, 2, 2)
for label, extra in (("normal", ""), ("forced", ", forceDispatch=true")):
    a = H.Decompiler("builds/main257.luau", extra).decompile(bc)[1]
    b = H.Decompiler("builds/LuauDecompiler_v17_wip.luau", extra).decompile(bc)[1]
    print(f"########## {label} state machines main={a.count('state machine')} new={b.count('state machine')}")
    print("\n".join(list(difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=4))[:300]))
for path in ("builds/main257.luau", "builds/LuauDecompiler_v17_wip.luau"):
    for mode, extra in (("normal", ""), ("forced", ", forceDispatch=true")):
        d = H.Decompiler(path, extra)
        for O, g in H.CONFIGS:
            st, det, _ = H.check(d, src, O, g)
            if st != "pass" or (O, g) == (2, 2):
                print(f"CHECK {path} {mode} O{O}g{g} {st} {det[:200]}")
print("# DONE")
