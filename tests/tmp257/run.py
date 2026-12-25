import sys
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3, pluau
cases = list(H.load_cases("tests/tmp257/cases.luau")) + [("fuzz3_67", F3.gen(67))]
L = pluau.Lua()
L.load_chunk("PROBE_LOG = {}")()
L.globals().set("DEC", L.load_chunk(open("builds/LuauDecompiler_v17_wip.luau").read(), name="=dec")()[0])
f = L.load_chunk("local bc = ... table.clear(PROBE_LOG) local ok, r = pcall(DEC.decompile, bc, {header=false, vectorCtor='vector.create'}) return tostring(r), table.concat(PROBE_LOG, '\\n')")
dec = lambda x: x.as_bytes().decode(errors="replace") if hasattr(x, "as_bytes") else str(x)
for name, src in cases:
    r, log = f(L.create_string(H.compile_src(src, 2, 2)))
    print(f"########## {name}\n{dec(log)}")
print("# DONE")
