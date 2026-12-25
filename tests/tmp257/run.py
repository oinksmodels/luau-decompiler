import sys, subprocess
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3, fuzz_r1 as F1, pluau
m = H.Decompiler("builds/main257.luau")
L = pluau.Lua()
L.load_chunk("PROBE_FIRE = {n = 0}")()
L.globals().set("DEC", L.load_chunk(open("builds/LuauDecompiler_v17_wip.luau").read(), name="=dec")()[0])
f = L.load_chunk("local bc = ... PROBE_FIRE.n = 0 local ok, r = pcall(DEC.decompile, bc, {header=false, vectorCtor='vector.create'}) return PROBE_FIRE.n, tostring(r)")
subprocess.check_call("python tests/suite_files.py > tests/all.luau", shell=True)
progs = [("suite:" + n, s) for n, s in H.load_cases("tests/all.luau")] + [(f"fuzz_r1:{k}", F1.gen(k)) for k in range(300)] + [(f"fuzz_r3b:{k}", F3.gen(k)) for k in range(300)]
for cfg in ((2, 2), (1, 2), (0, 2)):
    fired = changed = to_sm = from_sm = 0
    for name, src in progs:
        bc = H.compile_src(src, *cfg)
        if bc[:1] == b"\x00": continue
        n, t = f(L.create_string(bc))
        if not n: continue
        t = t.as_bytes().decode(errors="replace") if hasattr(t, "as_bytes") else str(t)
        fired += 1
        _, tm, _ = m.decompile(bc)
        a, b = tm.count("state machine"), t.count("state machine")
        ch = t.strip() != tm.strip()
        changed += ch; to_sm += b > a; from_sm += b < a
        print(f"FIRE O{cfg[0]}g{cfg[1]} {name} n={n} changed={ch} sm {a}->{b}", flush=True)
    print(f"CENSUS O{cfg[0]}g{cfg[1]} programs={len(progs)} fired={fired} changed={changed} structured_to_sm={to_sm} sm_to_structured={from_sm}", flush=True)
print("# DONE")
