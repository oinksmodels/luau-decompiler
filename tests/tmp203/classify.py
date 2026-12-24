import sys, re, subprocess, difflib, collections
sys.path.insert(0, "tests")
import harness_r3 as H, fuzz_r1 as F1, fuzz_r3b as F3
subprocess.check_call("python tests/suite_files.py > tests/all.luau", shell=True)
open("/tmp/ref.luau", "wb").write(subprocess.check_output(["git", "show", "05f600b082bbf283edd293a8243896a11b4cfe1a:builds/LuauDecompiler_v17_wip.luau"]))
REF, NEW = H.Decompiler("/tmp/ref.luau"), H.Decompiler("builds/LuauDecompiler_v17_wip.luau")
cases = dict(H.load_cases("tests/all.luau"))
_k, offs = H.code_offsets(open("/tmp/ref.luau").read())
def src_of(name):
    if name.startswith("fuzz3_"): return F3.gen(int(name[6:]))
    if name.startswith("fuzz"): return F1.gen(int(name[4:]))
    return cases[name]
CONT = re.compile(r"\bcontinue\b")
kinds = collections.Counter()
seen = set()
for line in open("tests/tmp_difftags.txt"):
    tag, mode = line.split()
    name, cfg, enc = tag.split("/")
    O, g = int(cfg[1]), int(cfg[3])
    src = src_of(name)
    allowed, opts = H.case_directives(src)
    bc = H.compile_src(src, O, g)
    if enc == "roblox":
        bc = H.roblox_encode(bc, offs(bc))
    extra = () if mode == "0" else ()
    okA, a, _ = REF.decompile(bc, *opts)
    okB, b, _ = NEW.decompile(bc, *opts)
    if mode == "2":
        kind = "strict(" + ("same-as-plain" if True else "") + ")"
    smA, smB = a.count("state machine"), b.count("state machine")
    cA, cB = len(CONT.findall(a)), len(CONT.findall(b))
    if smA < smB: k = "STRUCTURED->STATE_MACHINE"
    elif smA > smB: k = "STATE_MACHINE->STRUCTURED"
    elif not (okA and okB): k = "ERROR"
    elif cB < cA: k = "continue->if/else (%d fewer)" % (cA - cB)
    elif cB == cA: k = "OTHER same continue count"
    else: k = "MORE continue"
    if name.startswith("R203_"): k = "new test case: " + k
    kinds[k] += 1
    print(f"{tag} mode{mode}: {k} cont {cA}->{cB} sm {smA}->{smB}")
    key = (name, k)
    if mode == "0" and key not in seen and not name.startswith("R203_"):
        seen.add(key)
        d = list(difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=1))
        print("\n".join(d[:160]))
        if len(d) > 160: print(f"... {len(d)} diff lines")
    sys.stdout.flush()
print("##### KINDS")
for k, v in sorted(kinds.items()):
    print(f"{v:5d} {k}")
print("# CLASSIFY COMPLETE")
