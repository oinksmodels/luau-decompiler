"""Temporary (not for merge): print v16j and v17 decompiled text for sampled readability rows."""
import sys
import harness_r3 as H

REF = "./builds/LuauDecompiler_v16j_verified.luau"


def dump(new, path, shard):
    k, n = map(int, shard.split("/"))
    ref, cand = H.Decompiler(REF), H.Decompiler(new)
    for index, (name, src) in enumerate(H.load_cases(path)):
        if index % n != k:
            continue
        _, opts = H.case_directives(src)
        for O, g in H.CONFIGS:
            bc = H.compile_src(src, O, g)
            if bc[:1] == b"\0":
                print(f"COMPILE-ERROR {name} O{O}g{g}")
                continue
            for label, dec in (("v16j", ref), ("v17", cand)):
                ok, text, _ = dec.decompile(bc, *opts)
                print(f"DUMP-BEGIN {label} {name} O{O}g{g} ok={ok}")
                print(text)
                print(f"DUMP-END {label} {name} O{O}g{g}")


if __name__ == "__main__":
    dump(*sys.argv[1:4])
