import sys, difflib
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r3b as F3
src = F3.gen(67)
bc = H.compile_src(src, 2, 2)
a = H.Decompiler("builds/main257.luau").decompile(bc)[1]
lines = a.splitlines()
k = next(i for i, l in enumerate(lines) if "local cond2, cond3" in l)
print("########## MAIN main2 staged region")
print("\n".join(lines[k - 5:k + 120]))
print("# DONE")
