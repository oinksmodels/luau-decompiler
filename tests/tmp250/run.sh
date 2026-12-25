cd tests
python -u harness_r3.py ../builds/main250.luau tmp250/variants.luau normal 2>&1 | grep -v "Lua VM"
python -u harness_r3.py ../builds/LuauDecompiler_v17_wip.luau tmp250/variants.luau normal forced roblox 2>&1 | grep -v "Lua VM"
