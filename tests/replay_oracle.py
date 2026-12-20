"""equiv_r2.py REF_BUILD NEW_BUILD TESTFILE [--fuzz N] [--malformed N] -- optimization oracle (2026 session).
An optimization must not change ANY observable result. For every case x 9 configs (and fuzz seeds 0..N-1 at
O0g0/O2g2) compare REF vs NEW: header output (timing line removed), forced output, strict mode, ok flag,
lastErrorCount, lastInfo.detection/trailingBytes/opcodeKey; plain AND Roblox-encoded(+24 bytes).
--malformed N: N truncations + N corruptions per case at O1g1. Decompiler-internal error line numbers
("dec:NNNN:") are normalized because edits shift them.
--fuzz2 N / --fuzz3 N: also fuzz_r2 / fuzz_r3b seeds 0..N-1 (bigger programs, O0g0/O2g2).
--shard K/N: only programs with index % N == K (run N shards in parallel; sum the counts).
--configs O,g;O,g: compare only these optimization/debug configs for the test cases (default all 9).
Output for tools/compose_check.py: a first line "# equiv_r2 ref_sha256=.. new_sha256=.. test_sha256=.. ref=.. new=..
test=.. args=.." (which builds and test file this run compared), and every DIFF line ends with
" @@ in=<sha256(input bytecode)[:16]> ref=<sha256(repr(REF result))[:16]> new=<sha256(repr(NEW result))[:16]>" (the
exact input and full outputs; the printed reprs are cut at 160 characters)."""
import sys, random, hashlib, pluau, harness_r3 as H, fuzz_r1 as F
args = sys.argv[1:]
nf = int(args[args.index("--fuzz") + 1]) if "--fuzz" in args else 0
nm = int(args[args.index("--malformed") + 1]) if "--malformed" in args else 0
nf2 = int(args[args.index("--fuzz2") + 1]) if "--fuzz2" in args else 0
nf3 = int(args[args.index("--fuzz3") + 1]) if "--fuzz3" in args else 0
shard_k, shard_n = map(int, args[args.index("--shard") + 1].split("/")) if "--shard" in args else (0, 1)
# --configs O,g;O,g: compare only these configs for the test cases (default: all 9). tier_r1's quick tier uses 3.
CASE_CONFIGS = ([tuple(map(int, c.split(","))) for c in args[args.index("--configs") + 1].split(";")]
                if "--configs" in args else H.CONFIGS)
ref_b, new_b, path = args[0], args[1], args[2]
def h16(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8", "backslashreplace")).hexdigest()[:16]
print(f"# equiv_r2 ref_sha256={h16(open(ref_b, 'rb').read())} new_sha256={h16(open(new_b, 'rb').read())} "
      f"test_sha256={h16(open(path, 'rb').read())} ref={ref_b} new={new_b} test={path} args={' '.join(args[3:]) or '-'}", flush=True)
_k, offs = H.code_offsets(open(ref_b).read())
keep = []
def mk(build):
    L = pluau.Lua(); L.globals().set("DEC", L.load_chunk(open(build).read(), name="=dec")()[0])
    f = L.load_chunk("""local bc, mode, ctor, deinline = ...
local o = {vectorCtor = ctor, deinline = deinline}
if mode == 1 then o.forceDispatch = true elseif mode == 2 then o.strict = true end
local ok, r = pcall(DEC.decompile, bc, o)
r = tostring(r)
if ok then r = string.gsub(r, "^%-%- Decompiled in [%d%.]+ ms\\n", "", 1) end
r = string.gsub(r, "dec:%d+:", "dec:N:")
local i = DEC.lastInfo or {}
return ok, r, tostring(DEC.lastErrorCount), tostring(i.detection), tostring(i.trailingBytes), tostring(i.opcodeKey)""")
    keep.append((L, f))
    def run(bc, mode, opts):
        return tuple(x.as_bytes().decode(errors="replace") if hasattr(x, "as_bytes") else x for x in f(L.create_string(bc), mode, *opts))
    return run
ref, new = mk(ref_b), mk(new_b)
