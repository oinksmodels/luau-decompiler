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
kinds = collections.Counter()
seen = set()
for shard, items in sorted(want.items()):
    for tag, mode, ih in items:
        name = tag.split("/")[0]
        if ih not in inputs:
            kinds["UNRECOVERED"] += 1
            print(tag, mode, "UNRECOVERED")
            continue
        bc, opts = inputs[ih]
        okA, a, _ = REF.decompile(bc, *opts)
        okB, b, _ = NEW.decompile(bc, *opts)
        smA, smB = a.count("state machine"), b.count("state machine")
        cA, cB = len(CONT.findall(a)), len(CONT.findall(b))
        if a == b: k = "plain output identical (diff in strict/forced/info fields)"
        elif smA < smB: k = "STRUCTURED->STATE_MACHINE"
        elif smA > smB: k = "STATE_MACHINE->STRUCTURED"
        elif not (okA and okB): k = "ERROR"
        elif cB < cA: k = "continue->if/else"
        elif cB == cA: k = "OTHER same continue count"
        else: k = "MORE continue"
        if name.startswith("R203_"): k = "new #203 test case: " + k
        kinds[k] += 1
        print(f"{tag} mode{mode}: {k} cont {cA}->{cB} sm {smA}->{smB}")
        key = (name, k)
        if key not in seen and not name.startswith("R203_") and k != "continue->if/else":
            seen.add(key)
            d = list(difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=2))
            print("\n".join(d[:120]))
        sys.stdout.flush()
print("##### KINDS")
for k, v in sorted(kinds.items()):
    print(f"{v:5d} {k}")
print("# CLASSIFY COMPLETE")
