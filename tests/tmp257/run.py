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
# firing census at O2g2
L = pluau.Lua()
L.load_chunk("PROBE_FIRE = {n = 0}")()
L.globals().set("DEC", L.load_chunk(open("builds/LuauDecompiler_v17_wip.luau").read(), name="=dec")()[0])
f = L.load_chunk("local bc = ... PROBE_FIRE.n = 0 local ok, r = pcall(DEC.decompile, bc, {header=false, vectorCtor='vector.create'}) return PROBE_FIRE.n, tostring(r)")
subprocess.check_call("python tests/suite_files.py > tests/all.luau", shell=True)
progs = [("suite:" + n, s) for n, s in H.load_cases("tests/all.luau")] + [(f"fuzz_r1:{k}", F1.gen(k)) for k in range(300)] + [(f"fuzz_r3b:{k}", F3.gen(k)) for k in range(300)]
fired = 0; sm_new = 0; sm_changed = []; changed = 0
for name, src in progs:
    bc = H.compile_src(src, 2, 2)
    if bc[:1] == b"\x00": continue
    n, t = f(L.create_string(bc))
    t = t.as_bytes().decode(errors="replace") if hasattr(t, "as_bytes") else str(t)
    if n and n > 0:
        fired += 1
        _, tm, _ = m.decompile(bc)
        a, b = tm.count("state machine"), t.count("state machine")
        if t.strip() != tm.strip(): changed += 1
        if b > a: sm_changed.append(name)
        print(f"FIRE {name} n={n} sm_main={a} sm_new={b} changed={t.strip() != tm.strip()}", flush=True)
print(f"CENSUS programs={len(progs)} fired={fired} output_changed={changed} structured_to_sm={len(sm_changed)} {sm_changed[:10]}")
print("# DONE")
