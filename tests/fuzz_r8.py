"""Differential tests aimed at decompiler code the suites and earlier generators never execute.

python tests/fuzz_r8.py BUILD START COUNT [normal forced roblox] [--configs O,g;O,g]
python tests/fuzz_r8.py --dump SEED

Families (seed % 7), from the first coverage map (docs/COVERAGE_R1.md):
  repeat_until     repeat ... until with compound conditions, continue, locals captured in the body and read by the
                   condition (conditional back jumps, until-chains and continue/capture checks)
  reverse_const    constant-left arithmetic `k - x` and `k / x` (SUBRK, DIVRK) in constant chains, captured constants
                   and exponents
  multret_kept     multiple results and varargs kept in a register across later calls and read back in multret
                   positions
  long_linear      functions of 300+ instructions on one fall-through path with captured locals (lazy def-use mode)
  method_order     method calls on copied receivers and constructors inside value expressions, with observable
                   evaluation order
  forced_budget    near-limit locals with split constructors and generic loops entered from more than one place
                   (forced mode constructor moves and the iterator helper)
  self_shadow      closures capturing `self`, locals named self, and names redeclared after capture

Every observable is printed through show() (tables, functions and threads print as their type names) or report()
(error positions stripped). Every loop has an iteration cap.
"""
import random

from fuzz_r3a2 import run

PRELUDE = [
    "local function show(...)",
    "    local parts = {}",
    '    for i = 1, select("#", ...) do',
    "        local v = select(i, ...)",
    "        local ty = type(v)",
    '        parts[i] = if ty == "table" or ty == "function" or ty == "thread" or ty == "userdata" then ty else tostring(v)',
    "    end",
    '    print(table.concat(parts, " "))',
    "end",
    "local function report(ok, ...)",
    "    if ok then",
    "        show(ok, ...)",
    "    else",
    '        show(ok, (string.gsub(tostring((...)), "^[^\\n]-:%d+: ", "")))',
    "    end",
    "end",
    "local LOG = {}",
    "local function log(tag, v)",
    "    LOG[#LOG + 1] = tag",
    "    return v",
    "end",
]


def block(lines, n):
    return [" " * n + line for line in lines]


def repeat_until(r):
    lines = list(PRELUDE)
    cap = r.randint(4, 9)
    conds = [
        "i >= {cap}",
        "i >= {cap} or v > {a}",
        "i >= {cap} or (v > {a} and w < {b})",
        "(i >= {cap} or done) and not hold",
        "i >= {cap} or f() > {a}",
        "i >= {cap} or g(v) == {a}",
        "i >= {cap} or t.x > {a}",
        "i >= {cap} or v == nil",
        "i >= {cap} or not (v ~= {a})",
        "i >= {cap} or v >= w",
    ]
    lines += ["local fs = {}", "local function run(seed)", "    local i, w, done, hold = 0, seed, false, false",
              "    local t = {x = 0}",
              "    local function g(x) return x % 3 end"]
    body = ["i += 1"]
    has_continue = r.random() < 0.7
    capture = r.random() < 0.7
    early = r.random() < 0.5
    body.append(f"local v = (i * {r.randint(2, 5)} + w) % {r.randint(7, 13)}")
    if capture and early:
        body.append("local function f() return v + i end")
        body.append("fs[#fs + 1] = f")
    elif capture:
        body.append("local function f() return i end")
    else:
        body.append("local function f() return i * 2 end")
    if has_continue:
        body += [f"if v % {r.randint(2, 4)} == 0 then", '    log("skip", v)', "    continue", "end"]
    body += [r.choice(["w += v", "w -= 1", "t.x += v", "done = v > 8", "hold = not hold and v == 1"])]
    if capture and not early:
        body.append("fs[#fs + 1] = function() return v, w end")
    if r.random() < 0.4:
        body += [f"if w > {r.randint(20, 60)} then", "    break", "end"]
    cond = r.choice(conds).format(cap=cap, a=r.randint(2, 9), b=r.randint(10, 40))
    lines += ["    repeat", *block(body, 8), f"    until ({cond}) or i > 60", "    return i, w, t.x, done", "end"]
    lines += [f"show(run({s}))" for s in r.sample(range(-3, 12), 3)]
    lines += ["for k = 1, #fs do", "    show(k, fs[k]())", "end", 'print(table.concat(LOG, ","))']
    if r.random() < 0.5:
        # Nested repeat with an inner continue.
        lines += ["local n, m = 0, 0", "repeat", "    n += 1", "    local a = n", "    repeat",
                  "        m += 1", "        local b = m", "        if b % 2 == 0 then", "            continue",
                  "        end", "        fs[#fs + 1] = function() return a + b end",
                  f"    until b >= a or m > {r.randint(6, 12)}", f"until n >= {r.randint(2, 4)} and a + m > 3",
                  "show(n, m, #fs, fs[#fs]())"]
    return lines


def reverse_const(r):
    lines = list(PRELUDE)
    k1, k2 = r.randint(1, 255), r.randint(1, 255)
    x0 = r.choice(["3", "-2", "0.5", "7", "-0.25"])
    xs = [f"{k1} - x", f"{k2} / x", f"{k1} - (x - {k2})", f"{k2} / (x + 1)", f"{k1} - x * 2",
          f"({k1} - x) ^ 2", f"2 ^ ({k2 % 9} - x)", "1 - x", "1 / x", "0 - x", "255 / x", f"{k1} - {k2} / x"]
    exprs = xs + [f"{k1} - y", f"{k2} / y", f"{k1} - (y - x)"]
    shape = r.choice(["local", "captured", "loop", "chain"])
    if shape == "local":
        body = [f"local x = {x0}", f"local y = {r.choice(xs)}"]
        body += [f"local z{n} = {r.choice(exprs)}" for n in range(r.randint(2, 5))]
        names = ["y"] + [f"z{n}" for n in range(len(body) - 2)]
        body.append(f"show({', '.join(names)})")
    elif shape == "captured":
        body = [f"local x = {x0}", f"local y = {r.choice(xs)}",
                f"local function get() return {r.choice(exprs)}, y end", "show(get())",
                r.choice(["x = x + 1", "", "y = -y"]), "show(get())"]
    elif shape == "loop":
        body = ["local acc = 0", f"for x = 1, {r.randint(2, 5)} do", f"    local y = {r.choice(xs)}",
                f"    acc += {r.choice(exprs)}", "    show(x, y)", "end", "show(acc)"]
    else:
        body = [f"local x = {x0}", f"local y = {r.choice(xs)}", "local a = y", f"local b = {k1} - a",
                f"local c = {k2} / b", "local d = c ^ 2", f"local e = {k1} - d", "show(a, b, c, d, e)"]
    lines += ["local function run()", *block([b for b in body if b], 4), "end", "run()",
              "report(pcall(run))"]
    return lines


def multret_kept(r):
    lines = list(PRELUDE)
    lines += ["local function many(n)", "    if n <= 0 then", "        return", "    end",
              "    return n, nil, n * 2, nil", "end",
              'local function bump(...) log("bump", 0) return select("#", ...) end',
              "local function pass(...) return ... end"]
    shapes = [
        ["local a = many(n)", "bump()", "show(a, pass(many(n)))"],
        ["local t = {many(n)}", "bump(many(n))", "show(#t, select(\"#\", many(n)))"],
        ["local a, b, c, d = many(n)", "bump(...)", "show(a, b, c, d, ...)"],
        ["local packed = table.pack(...)", "bump(many(n))", "show(packed.n, pass(...))"],
        ["local x = ...", "bump()", "show(x, select(\"#\", ...), pass(...))"],
        ["local a, b = ...", "local c = many(n)", "bump(a, b)", "show(a, b, c, ...)"],
        ["local f = many", "local r = {f(n)}", "bump(r)", "show(#r, pass(table.unpack(r, 1, 4)))"],
        ["local a = (many(n))", "local b = pass(many(n))", "bump()", "show(a, b, many(n))"],
        ["local v = ...", "if v then", "    bump(...)", "end", "show(v, ...)"],
        ["local s = select(2, ...)", "bump(...)", "show(s, select(-1, ...))"],
    ]
    body = []
    for shape in r.sample(shapes, r.randint(2, 4)):
        body += ["do", *block(shape, 4), "end"]
    body.append("return many(n)")
    lines += ["local function run(n, ...)", *block(body, 4), "end"]
    for n in r.sample([0, 1, 2, 3], 2):
        args = r.choice(["", "nil", "1, nil", "nil, nil, 3", "'a', 'b'"])
        lines.append(f"report(pcall(run, {n}{', ' if args else ''}{args}))")
    lines += ["report(pcall(run, 2, nil))", 'print(table.concat(LOG, ","))']
    return lines


def long_linear(r):
    # Many definitions of one local reaching many reads push the def-use count past the eager budget
    # (8 per instruction + 4096), which switches the analysis to its lazy mode.
    lines = list(PRELUDE)
    defs, reads = r.randint(70, 90), r.randint(200, 250)
    body = ["local x, s, w = 0, 0, 0", "local t = {}", "for k = 1, 16 do", "    t[k] = (k * 7) % 11", "end"]
    if r.random() < 0.5:
        body.append("local function peek() return x, s, w end")
    for k in range(defs):
        body.append(r.choice([f"if t[{k % 16 + 1}] > {r.randint(2, 9)} then x = {k} end",
                              f"if s > {k} then x = {k} end",
                              f"if t[{k % 16 + 1}] == {r.randint(0, 10)} then x = x + {k} end"]))
    for k in range(reads):
        body.append(r.choice(["s = s + x", "w = (w + x) % 1000", f"t[{k % 16 + 1}] = x", "s = s - x % 3"]))
    if "local function peek() return x, s, w end" in body:
        body.append("show(peek())")
    body.append("return x, s, w, t[1], t[16]")
    lines += ["local function run()", *block(body, 4), "end", "show(run())"]
    return lines


def method_order(r):
    lines = list(PRELUDE)
    lines += ["local n = 0",
              "local function tick(tag)", "    n += 1", '    LOG[#LOG + 1] = tag .. n', "    return n", "end",
              "local Obj = {}", "Obj.__index = Obj",
              "function Obj.new(v)", "    return setmetatable({v = v}, Obj)", "end",
              'function Obj:m(a, b) LOG[#LOG + 1] = "m" .. self.v return self.v + (a or 0) + (b or 0) end',
              'function Obj:get() LOG[#LOG + 1] = "get" .. self.v return self end',
              "local obj, other = Obj.new(1), Obj.new(2)"]
    exprs = [
        'local o = obj\n    obj = other\n    local v = o:m(tick("a"), tick("b"))',
        'local o = obj\n    local v = if tick("c") > 1 then o:m(tick("d")) else {tick("e"), k = tick("f")}',
        'local o = obj\n    local v = o:get():m(tick("g"))\n    obj = other',
        'local v = {obj:m(tick("h")), obj:get().v, [tick("i")] = obj:m()}',
        'local o = obj\n    local v = o:m(o:m(tick("j")), (function() obj = other return tick("k") end)())',
        'local v = obj:m(tick("l")) + ({tick("m")})[1] * obj:get():m()',
        'local o = obj\n    local v = tick("n") > 0 and o:m(tick("o")) or {o:m()}',
        'local t = {x = obj}\n    local v = t.x:m(tick("p"), (function() t.x = other return 1 end)())',
    ]
    body = []
    for e in r.sample(exprs, r.randint(2, 4)):
        body += ["do", *block(e.split("\n    "), 4), "    show(type(v) == \"table\" and #v or v)", "end"]
    lines += ["local function run()", *block(body, 4), "end", "run()", "obj, other = Obj.new(3), Obj.new(4)", "run()",
              'print(table.concat(LOG, ","))']
    return lines


def forced_budget(r):
    lines = list(PRELUDE)
    count = r.randint(150, 185)
    decls = []
    for i in range(0, count, 10):
        names = [f"l{j}" for j in range(i, min(i + 10, count))]
        decls.append(f"local {', '.join(names)} = {', '.join(f'x + {j}' for j in range(i, min(i + 10, count)))}")
    lines += ["local It = setmetatable({}, {__iter = function(t)", "    local i = 0", "    return function()",
              "        i += 1", "        if i <= 3 then", "            return i, i * 2", "        end", "    end", "end})"]
    body = decls + [
        f"local t = {{l1, log(\"a\", l2), k = l3, [l4] = log(\"b\", l5), l{count - 1}}}",
        "local acc = 0",
        "for k, v in pairs({4, 5, 6}) do",
        "    if k == 2 then",
        "        for i, w in It do",
        "            acc += i * w",
        "            if w > 3 then break end",
        "        end",
        "        continue",
        "    end",
        "    acc += v",
        "end",
        "for i, w in It do",
        "    if acc > 100 then break end",
        "    acc += w + #t",
        "end",
        f"return acc, #t, t.k, l0 + l{count - 1}",
    ]
    lines += ["local function run(x)", *block(body, 4), "end", f"show(run({r.randint(1, 9)}))",
              'print(table.concat(LOG, ","))']
    return lines


def self_shadow(r):
    lines = list(PRELUDE)
    lines += ["local T = {}", "T.__index = T", "function T.new(v)", "    return setmetatable({v = v}, T)", "end"]
    shapes = [
        ["function T:a()", "    local function inner() return self.v end", "    return inner", "end"],
        ["function T:b()", "    local self2 = self", "    local self = {v = self.v + 1}",
         "    return function() return self.v, self2.v end", "end"],
        ["local function c(self)", "    return function() return self.v * 2 end", "end", "T.c = c"],
        ["function T:d()", "    local v = self.v", "    local f = function() return v end", "    local v = v + 10",
         "    return function() return f(), v end", "end"],
        ["function T:e(n)", "    local fs = {}", "    for i = 1, n do", "        local self = {v = i}",
         "        fs[i] = function() return self.v end", "    end", "    return function()",
         "        local s = 0", "        for _, f in fs do", "            s += f()", "        end",
         "        return s, self.v", "    end", "end"],
    ]
    chosen = r.sample(range(len(shapes)), r.randint(2, 4))
    for k in chosen:
        lines += shapes[k]
    calls = {0: "show(o:a()())", 1: "show(o:b()())", 2: "show(T.c(o)())", 3: "show(o:d()())", 4: "show(o:e(3)())"}
    lines += [f"local o = T.new({r.randint(1, 9)})"] + [calls[k] for k in chosen]
    return lines


FAMILIES = (repeat_until, reverse_const, multret_kept, long_linear, method_order, forced_budget, self_shadow)


def family_for(seed):
    return FAMILIES[seed % len(FAMILIES)]


def gen(seed):
    return "\n".join(family_for(seed)(random.Random(seed))) + "\n"


if __name__ == "__main__":
    run(gen, "fuzz_r8", lambda seed: family_for(seed).__name__, 0)
