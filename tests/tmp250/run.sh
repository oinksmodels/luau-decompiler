set -x
cd tests
for b in ../builds/main250.luau ../builds/LuauDecompiler_v17_wip.luau; do
  python -u harness_r3.py $b regress.d/0250-self-capture-join.luau normal forced roblox 2>&1 | grep -v "Lua VM"
done
cd ..
python -u - <<'PY'
import sys
sys.path.insert(0, "tests")
import harness_r3 as H
cases = H.load_cases("tests/regress.d/0250-self-capture-join.luau")
for path in ("builds/main250.luau", "builds/LuauDecompiler_v17_wip.luau"):
    d = H.Decompiler(path)
    for name, src in cases:
        if "reduced" in name: continue
        for O, g in ((2, 0), (2, 1)):
            ok, t, _ = d.decompile(H.compile_src(src, O, g))
            print(f"===== {path} {name} O{O}g{g}\n{t}")
PY
