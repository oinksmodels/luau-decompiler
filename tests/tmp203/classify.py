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
import hashlib, random
def h16(data):
    return hashlib.sha256(data).hexdigest()[:16]
want = collections.defaultdict(list)  # shard -> [(tag, mode, inhash)]
for line in open("tests/tmp_diffin.txt"):
    k, tag, mode, ih = line.split()
    want[int(k)].append((tag, mode, ih))
# replay equiv_r2's program list / malformed generation per shard to recover each differing input
inputs = {}
base = list(H.load_cases("tests/all.luau"))
import fuzz_r2 as F2
progs_all = base + [(f"fuzz{s}", F1.gen(s)) for s in range(300)] + [(f"fuzz2_{s}", F2.gen(s)) for s in range(100)] + [(f"fuzz3_{s}", F3.gen(s)) for s in range(100)]
for shard, items in want.items():
    need = {ih for _, _, ih in items}
    names = {t.split("/")[0] for t, _, _ in items}
    progs = [x for n_, x in enumerate(progs_all) if n_ % 8 == shard]
    rng = random.Random(7)
    for name, src in progs:
        allowed, opts = H.case_directives(src)
        if name in names:
            for O, g in (H.CONFIGS if not name.startswith("fuzz") else [(0, 0), (2, 2)]):
                bc = H.compile_src(src, O, g)
                if bc[:1] == b"\x00": continue
                for enc, b2 in (("plain", bc), ("roblox", H.roblox_encode(bc, offs(bc)) if "roblox" in allowed else None)):
                    if b2 is not None and h16(b2) in need:
                        inputs[h16(b2)] = (b2, opts)
        if "normal" in allowed and not name.startswith("fuzz"):
            bc = H.compile_src(src, 1, 1)
            if bc[:1] == b"\x00": continue
            for _ in range(30):
                t = bc[:rng.randrange(1, len(bc))]
                if name in names and h16(t) in need: inputs[h16(t)] = (t, opts)
                b = bytearray(bc)
                for _ in range(rng.randint(1, 4)): b[rng.randrange(1, len(b))] = rng.randrange(256)
                b = bytes(b)
                if name in names and h16(b) in need: inputs[h16(b)] = (b, opts)
import os, pickle, tempfile
kinds = collections.Counter()
CHILD = r"""
import sys, pickle
sys.path.insert(0, "tests")
import harness_r3 as H
bc, opts = pickle.load(open(sys.argv[1], "rb"))
okv, trace = H.run_bytecode(bc)
res = []
for path in ("/tmp/ref.luau", "builds/LuauDecompiler_v17_wip.luau"):
    d = H.Decompiler(path)
    ok, text, _ = d.decompile(bc, *opts)
    if not ok:
        res.append("decompile-error"); continue
    cbc = H.compile_src(text, 1, 1)
    if cbc[:1] == b"\x00":
        res.append("compile-error"); continue
    ok2, tr2 = H.run_bytecode(cbc)
    res.append("same" if (okv and ok2 and tr2 == trace) else ("orig-not-runnable" if not okv else "DIFFERENT"))
print(f"bytecode-runs={okv} ref={res[0]} new={res[1]}")
"""
open("/tmp/child.py", "w").write(CHILD)
for shard, items in sorted(want.items()):
    for tag, mode, ih in items:
        if ih not in inputs:
            kinds["UNRECOVERED"] += 1
            continue
        pickle.dump(inputs[ih], open("/tmp/in.pkl", "wb"))
        try:
            r = subprocess.run([sys.executable, "/tmp/child.py", "/tmp/in.pkl"], capture_output=True, text=True, timeout=120)
            lines = [l for l in r.stdout.splitlines() if l.startswith("bytecode-runs")]
            k = lines[-1] if lines else f"child-crash rc={r.returncode}"
        except subprocess.TimeoutExpired:
            k = "child-timeout"
        kinds[k] += 1
        print(tag, ih, k, flush=True)
print("##### KINDS")
for k, v in sorted(kinds.items()):
    print(f"{v:5d} {k}")
print("# CLASSIFY COMPLETE")
