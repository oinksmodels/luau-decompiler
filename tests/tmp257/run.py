import sys, subprocess
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3, fuzz_r1 as F1, pluau
cases = list(H.load_cases("tests/tmp257/cases.luau")) + [("fuzz3_67", F3.gen(67))]
d = H.Decompiler("builds/LuauDecompiler_v17_wip.luau")
m = H.Decompiler("builds/main257.luau")
for name, src in cases:
    for O, g in H.CONFIGS:
        st, det, text = H.check(d, src, O, g)
        _, tm, _ = m.decompile(H.compile_src(src, O, g))
        print(f"{name} O{O}g{g} {st} sm_new={(text or '').count('state machine')} sm_main={tm.count('state machine')} same={(text or '').strip() == tm.strip()} {det[:120]}", flush=True)
L = pluau.Lua()
L.load_chunk("PROBE_FIRE = {n = 0}")()
L.globals().set("DEC", L.load_chunk(open("builds/LuauDecompiler_v17_wip.luau").read(), name="=dec")()[0])
f = L.load_chunk("local bc = ... PROBE_FIRE.n = 0 local ok, r = pcall(DEC.decompile, bc, {header=false, vectorCtor='vector.create'}) return PROBE_FIRE.n, tostring(r)")
for name, src in cases[:2]:
    n, t = f(L.create_string(H.compile_src(src, 2, 2)))
    t = t.as_bytes().decode(errors="replace") if hasattr(t, "as_bytes") else str(t)
    print(f"########## {name} fired={n}")
    k = t.find("main1")
    print(t[k:k+2600])
print("# DONE")
