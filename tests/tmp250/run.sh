cd tests
python -u harness_r3.py ../builds/main250.luau tmp250/variants.luau normal 2>&1 | grep -v "Lua VM"
python -u harness_r3.py ../builds/LuauDecompiler_v17_wip.luau tmp250/variants.luau normal forced roblox 2>&1 | grep -v "Lua VM"
cd ..
python -u - <<'PY'
import sys
sys.path.insert(0, "tests")
import harness_r3 as H
cases = H.load_cases("tests/tmp250/variants.luau")
for path in ("builds/main250.luau", "builds/LuauDecompiler_v17_wip.luau"):
    d = H.Decompiler(path)
    for name, src in cases:
        ok, t, _ = d.decompile(H.compile_src(src, 2, 0))
        body = t[t.find("main1"):]
        print(f"===== {path} {name} O2g0\n{body[:1500]}")
PY
