"""TEMPORARY scratch (#99): print unified diffs of main vs branch output for listed equiv differences."""
import difflib, sys
sys.argv = sys.argv[:1]
import harness_r3 as H, pluau
import fuzz_r3b as F3

NAMES = ["R077_P01_big_function_preserves_elseif_exit", "and_or_with_calls", "R104_FGIJ_BA_r4h_seed38_latent_sched7",
         "R105_RBM05_BV03_while_loop", "R105_RBM04_BV02_repeat_once", "R105_RBM03_BV01_f1_no_loop",
         "R105_RBM01_R4A_NEW13_entry_f1_no_loop_f2_repeat_f3_while", "R099_mixed_and_or", "R099_counted_chains"]
FUZZ = [82, 57, 67, 35, 18, 84, 63, 60, 44, 4, 31, 26, 17]


def mk(build):
    L = pluau.Lua()
    L.globals().set("DEC", L.load_chunk(open(build).read(), name="=dec")()[0])
    f = L.load_chunk("local bc = ... local ok, r = pcall(DEC.decompile, bc, {header = false}) return tostring(r)")
    return lambda bc: (lambda x: x.as_bytes().decode(errors="replace") if hasattr(x, "as_bytes") else str(x))(
        f(L.create_string(bc))[0])


ref = mk(".scratch/ref.luau")
VARIANTS = {"full": "", "nochain": "__NO_CHAIN = true", "notested": "__NO_TESTED = true", "noskip": "__NO_SKIP = true"}
news = {}
for k, pre in VARIANTS.items():
    L = pluau.Lua()
    L.load_chunk(pre or "local _ = 0")()
    L.globals().set("DEC", L.load_chunk(open("builds/LuauDecompiler_v17_wip.luau").read(), name="=dec")()[0])
    f = L.load_chunk("local bc = ... local ok, r = pcall(DEC.decompile, bc, {header = false}) return tostring(r)")
    news[k] = (lambda f, L: lambda bc: (lambda x: x.as_bytes().decode(errors="replace") if hasattr(x, "as_bytes") else str(x))(f(L.create_string(bc))[0]))(f, L)
cases = dict(H.load_cases("tests/all.luau"))
progs = [(n, cases[n], H.CONFIGS) for n in NAMES[:7]] + [(f"fuzz3_{s}", F3.gen(s), [(0, 0), (2, 2)]) for s in FUZZ]
for name, src, configs in progs:
    for O, g in configs:
        bc = H.compile_src(src, O, g)
        if bc[:1] == b"\x00":
            continue
        a = ref(bc)
        cells = []
        for k, fn in news.items():
            b = fn(bc)
            sm = "SM" if "state machine" in b else ""
            cells.append(f"{k}={'same' if a == b else 'diff'}{sm}:{b.count(chr(10))}")
        print(f"{name} O{O}g{g} main:{a.count(chr(10))}{'SM' if 'state machine' in a else ''} " + " ".join(cells), flush=True)
