--== CF_RD_R095_N2_two_cuts_dynamic_nil_key_error_stays
-- NEW1 (fix_62127): constructor cut more than once (O2-inlined h2 / hk, and-or) with dynamic-key stores in
-- later blocks; observes #t, rawlen, pairs order, effects and nil-key error timing
local ev = {}
local function L(tag, v) ev[#ev + 1] = tag return v end
local function h2(a)
	if a > 1 then return a - 1 end
	return a * 2 + 2
end
local function hk(a)
	if a > 1 then return nil end
	return a + 1
end
local function show(ok, t)
	if not ok then
		print(false, (string.gsub(tostring(t), "^.-:%d+: ", "")), table.concat(ev, ","))
	else
		local ks = {}
		for k, v in pairs(t) do ks[#ks + 1] = tostring(k) .. "=" .. tostring(v) end
		print(#t, rawlen(t), table.concat(ks, " "), table.concat(ev, ","))
	end
	table.clear(ev)
end
function N_CALL(fn, i) return fn(i) end
local function f(x, c)
	return {nil, [2] = 0, [hk(x)] = 7, (c and L("c", 1) or 2), x, [4] = -1, L("t", 8)}
end
show(pcall(f, 1, true))
show(pcall(f, 3, true))

--== CF_RD_DG_CG1C_MV_TABLE_FIRST_LEDGER
-- the table is the FIRST of two values: its local starts after the second value's code (no CG1c proof either way)
local t, z = {}, 0
t.c = "w"
t.on = "w"
t.name = 27
local r = {} for k in pairs(t) do r[#r + 1] = k end print(z, table.concat(r, ","))

--== CF_RD_CH_NEW7_FORCED_CUT_CTOR_INT_KEY_DISABLES_PADDING
-- [2] is inside the four positional entries already emitted. It must not
-- suppress the reservation for slots 5..9 after the constructor is cut.
local count = 0
local function tick(v)
	count += 1
	return v
end
local function row(flag)
	local t = {"a", "b", "c", [2] = "B", "d", [1] = if flag then "A" else {id = 1}, tick(nil), count, nil, nil, [4] = if flag then "D" else {id = 4}, "j"}
	return t
end
local t = row(false)
print(#t, type(t[1]), t[2], type(t[4]), t[9], count)

--== CF_RD_R102_BIM_and_andor12_Hv_cmp
-- v16k fix_k BI: gen_r5b's BI matrix (tasks/gen_r5b/work/bi_matrix.luau, commit 79badc43; fails on k5/a17 in every mode)
local ev = {}
local function V(t, n) ev[#ev + 1] = t return n end
local H = {}
function H.b(t, b) ev[#ev + 1] = t return b end
function H.v(t, n) ev[#ev + 1] = t return n end
local O = setmetatable({}, {__index = {m = function(self, x) ev[#ev + 1] = "m" return x end}})
local P = setmetatable({}, {__index = function(_, k) ev[#ev + 1] = "i" return 1 end})
local function run(i)
    local ok = (i == 1) and H.b("b", false)
    if H.v("v", i) <= (ok and 1 or 2) then return 1 end return 2
end
print(run(1), run(2), table.concat(ev, " "))

--== CF_RD_R159_metamethod_comparison_order
-- Comparisons that call __lt / __le / __eq: every call happens once, in source order, until the chain is decided.
local log = {}
local mt = {}
mt.__lt = function(a, b)
	table.insert(log, "lt " .. tostring(rawget(a, "n")) .. " " .. tostring(rawget(b, "n")))
	return rawget(a, "n") < rawget(b, "n")
end
mt.__le = function(a, b)
	table.insert(log, "le " .. tostring(rawget(a, "n")) .. " " .. tostring(rawget(b, "n")))
	return rawget(a, "n") <= rawget(b, "n")
end
mt.__eq = function(a, b)
	table.insert(log, "eq " .. tostring(rawget(a, "n")) .. " " .. tostring(rawget(b, "n")))
	return rawget(a, "n") == rawget(b, "n")
end
local function V(n)
	return setmetatable({ n = n }, mt)
end
local function f(x, y, z)
	return x < y and y <= z and x ~= y and y ~= z and x < z and z <= z and x ~= z and y < z and x <= y
end
local function g(x, y, z)
	return x == y or y == z or z < x or y < x or z <= x or x == z or y <= x
end
print(f(V(1), V(2), V(3)), g(V(1), V(2), V(3)), f(V(2), V(2), V(3)), g(V(3), V(2), V(1)))
print(table.concat(log, ", "))

--== CF_RD_AYC01_callbacks_depth6
-- AYC-k: nested rendering must preserve the enclosing expression and its result.
local function node(k, kids)
	return { name = "node " .. k, onClick = function(x) return x + k end, kids = kids }
end
local tree = {
	name = "root",
	onClick = function(x) return x * 2 end,
	kids = {
		{
			name = "a",
			onClick = function(x) return x - 1 end,
			kids = {
				{
					name = "b",
					onClick = function(x) return x + 10 end,
					kids = {
						{
							name = "c",
							onClick = function(x) return x .. "!" end,
							kids = { node(1, {}), node(2, { node(3, {}) }) },
						},
					},
				},
			},
		},
	},
}
local n, t = 0, tree
while t do
	local r = t.onClick(3)
	n += type(r) == "number" and r or #r
	t = t.kids[1]
end
print(n)

--== CF_RD_DG193_STYLE_FIELDS
local function build(a)
	local z, t = 0, {}
	t.c = a
	t.on = a
	return z, t
end
return build

--== CF_RD_fuzz_r2_3
local LOG = {}
local function log(...)
	local n = select('#', ...)
	local t = {}
	for i = 1, n do local v = select(i, ...) t[i] = type(v) == 'number' and string.format('%.6g', v) or tostring(v) end
	LOG[#LOG + 1] = table.concat(t, ' ')
end
local function T(x) LOG[#LOG + 1] = 'T' .. tostring(x) return x end
local KC = 0
local function K(k) KC += 1 return k end
local CT = {0, 0, 0}
local VM = {}
VM.__index = function(t, k) return 'idx:' .. tostring(k) end
VM.__add = function(a, b) return setmetatable({n = a.n + b.n}, VM) end
VM.__eq = function(a, b) return a.n == b.n end
VM.__lt = function(a, b) return a.n < b.n end
VM.__le = function(a, b) return a.n <= b.n end
VM.__concat = function(a, b) return 'V' .. tostring(a.n) .. tostring(b) end
VM.__len = function(a) return a.n * 10 end
VM.__call = function(a, x) return a.n + x end
local function V(n) return setmetatable({n = n}, VM) end
local function VA(...) return select('#', ...), ... end
local function RANGE(n) local i = 0 return function() i += 1 if i <= n then return i, i * i end end end
local PL = {}
local PX = setmetatable({}, {__newindex = function(t, k, v) PL[#PL + 1] = k rawset(t, k, v) end})
local x1 = 10
local x2 = 7
local x3 = -4
local x4 = 2.5
local function main(a0)
	local co5 = coroutine.wrap(function(a) for q = 1, 3 do a = coroutine.yield(a + q) end return 'done' end)
	log(co5(1), co5(10), co5(100), co5(0))
	return a0
end
log(main(3))
log(main(-2))
print(table.concat(LOG, '\n'))

--== CF_RD_fuzz_r8_3
local function show(...)
    local parts = {}
    for i = 1, select("#", ...) do
        local v = select(i, ...)
        local ty = type(v)
        parts[i] = if ty == "table" or ty == "function" or ty == "thread" or ty == "userdata" then ty else tostring(v)
    end
    print(table.concat(parts, " "))
end
local function report(ok, ...)
    if ok then
        show(ok, ...)
    else
        show(ok, (string.gsub(tostring((...)), "^[^\n]-:%d+: ", "")))
    end
end
local LOG = {}
local function log(tag, v)
    LOG[#LOG + 1] = tag
    return v
end
local function run()
    local x, s, w = 0, 0, 0
    local t = {}
    for k = 1, 16 do
        t[k] = (k * 7) % 11
    end
    if s > 0 then x = 0 end
    if t[2] > 3 then x = 1 end
    if t[3] == 4 then x = x + 2 end
    if t[4] == 3 then x = x + 3 end
    if t[5] == 8 then x = x + 4 end
    if t[6] == 6 then x = x + 5 end
    if t[7] == 3 then x = x + 6 end
    if s > 7 then x = 7 end
    if t[9] > 2 then x = 8 end
    if t[10] > 4 then x = 9 end
    if s > 10 then x = 10 end
    if t[12] == 9 then x = x + 11 end
    if s > 12 then x = 12 end
    if s > 13 then x = 13 end
    if t[15] > 3 then x = 14 end
    if s > 15 then x = 15 end
    if s > 16 then x = 16 end
    if s > 17 then x = 17 end
    if t[3] == 8 then x = x + 18 end
    if t[4] > 8 then x = 19 end
    if t[5] > 7 then x = 20 end
    if t[6] == 9 then x = x + 21 end
    if t[7] == 5 then x = x + 22 end
    if t[8] > 3 then x = 23 end
    if t[9] > 6 then x = 24 end
    if t[10] == 7 then x = x + 25 end
    if s > 26 then x = 26 end
    if t[12] > 3 then x = 27 end
    if s > 28 then x = 28 end
    if t[14] > 8 then x = 29 end
    if t[15] == 6 then x = x + 30 end
    if s > 31 then x = 31 end
    if s > 32 then x = 32 end
    if t[2] > 2 then x = 33 end
    if s > 34 then x = 34 end
    if s > 35 then x = 35 end
    if s > 36 then x = 36 end
    if t[6] > 7 then x = 37 end
    if s > 38 then x = 38 end
    if t[8] == 10 then x = x + 39 end
    if t[9] == 9 then x = x + 40 end
    if t[10] == 6 then x = x + 41 end
    if s > 42 then x = 42 end
    if s > 43 then x = 43 end
    if s > 44 then x = 44 end
    if s > 45 then x = 45 end
    if t[15] == 0 then x = x + 46 end
    if s > 47 then x = 47 end
    if t[1] == 9 then x = x + 48 end
    if t[2] > 6 then x = 49 end
    if t[3] > 2 then x = 50 end
    if t[4] == 4 then x = x + 51 end
    if t[5] == 4 then x = x + 52 end
    if s > 53 then x = 53 end
    if s > 54 then x = 54 end
    if s > 55 then x = 55 end
    if t[9] == 0 then x = x + 56 end
    if t[10] == 4 then x = x + 57 end
    if s > 58 then x = 58 end
    if t[12] > 5 then x = 59 end
    if t[13] == 10 then x = x + 60 end
    if t[14] == 1 then x = x + 61 end
    if t[15] == 5 then x = x + 62 end
    if t[16] > 5 then x = 63 end
    if t[1] == 5 then x = x + 64 end
    if s > 65 then x = 65 end
    if t[3] > 6 then x = 66 end
    if t[4] > 2 then x = 67 end
    if t[5] > 7 then x = 68 end
    if t[6] == 5 then x = x + 69 end
    if s > 70 then x = 70 end
    if s > 71 then x = 71 end
    if s > 72 then x = 72 end
    if s > 73 then x = 73 end
    if s > 74 then x = 74 end
    if t[12] > 4 then x = 75 end
    if t[13] == 9 then x = x + 76 end
    s = s - x % 3
    w = (w + x) % 1000
    s = s + x
    s = s - x % 3
    t[5] = x
    t[6] = x
    w = (w + x) % 1000
    s = s + x
    t[9] = x
    s = s + x
    w = (w + x) % 1000
    s = s + x
    s = s + x
    w = (w + x) % 1000
    s = s - x % 3
    s = s + x
    s = s + x
    s = s - x % 3
    s = s + x
    w = (w + x) % 1000
    t[5] = x
    w = (w + x) % 1000
    s = s + x
    s = s - x % 3
    s = s + x
    s = s + x
    t[11] = x
    w = (w + x) % 1000
    t[13] = x
    s = s - x % 3
    s = s + x
    t[16] = x
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s + x
    s = s + x
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[7] = x
    w = (w + x) % 1000
    s = s + x
    s = s - x % 3
    s = s - x % 3
    s = s + x
    t[13] = x
    w = (w + x) % 1000
    t[15] = x
    s = s - x % 3
    s = s + x
    s = s - x % 3
    t[3] = x
    s = s + x
    s = s + x
    w = (w + x) % 1000
    s = s + x
    s = s + x
    s = s + x
    s = s + x
    s = s - x % 3
    s = s + x
    s = s + x
    s = s - x % 3
    t[15] = x
    w = (w + x) % 1000
    t[1] = x
    s = s + x
    t[3] = x
    s = s - x % 3
    s = s - x % 3
    t[6] = x
    t[7] = x
    t[8] = x
    w = (w + x) % 1000
    t[10] = x
    s = s - x % 3
    s = s + x
    w = (w + x) % 1000
    s = s + x
    s = s - x % 3
    s = s + x
    w = (w + x) % 1000
    s = s + x
    t[3] = x
    s = s - x % 3
    s = s - x % 3
    s = s + x
    s = s - x % 3
    s = s + x
    t[9] = x
    s = s - x % 3
    t[11] = x
    s = s - x % 3
    s = s - x % 3
    s = s - x % 3
    s = s + x
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[2] = x
    s = s + x
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    w = (w + x) % 1000
    s = s + x
    t[9] = x
    t[10] = x
    t[11] = x
    s = s + x
    s = s - x % 3
    s = s + x
    s = s - x % 3
    s = s + x
    t[1] = x
    s = s + x
    s = s + x
    s = s - x % 3
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s - x % 3
    s = s + x
    s = s + x
    s = s + x
    s = s - x % 3
    w = (w + x) % 1000
    s = s + x
    t[14] = x
    s = s + x
    s = s + x
    s = s + x
    s = s - x % 3
    t[3] = x
    t[4] = x
    s = s + x
    s = s + x
    w = (w + x) % 1000
    s = s + x
    s = s + x
    s = s + x
    t[11] = x
    w = (w + x) % 1000
    s = s + x
    w = (w + x) % 1000
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s - x % 3
    s = s - x % 3
    t[3] = x
    t[4] = x
    s = s - x % 3
    t[6] = x
    s = s - x % 3
    s = s + x
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s + x
    s = s - x % 3
    s = s - x % 3
    s = s - x % 3
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[9] = x
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[12] = x
    w = (w + x) % 1000
    t[14] = x
    s = s - x % 3
    t[16] = x
    w = (w + x) % 1000
    t[2] = x
    s = s + x
    t[4] = x
    s = s - x % 3
    s = s - x % 3
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[9] = x
    w = (w + x) % 1000
    t[11] = x
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    s = s - x % 3
    w = (w + x) % 1000
    s = s - x % 3
    s = s + x
    s = s - x % 3
    s = s + x
    s = s - x % 3
    s = s + x
    s = s - x % 3
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s + x
    w = (w + x) % 1000
    t[12] = x
    w = (w + x) % 1000
    w = (w + x) % 1000
    t[15] = x
    w = (w + x) % 1000
    w = (w + x) % 1000
    s = s + x
    t[3] = x
    w = (w + x) % 1000
    s = s + x
    t[6] = x
    w = (w + x) % 1000
    s = s - x % 3
    s = s + x
    s = s + x
    s = s + x
    s = s + x
    t[13] = x
    t[14] = x
    s = s + x
    t[16] = x
    s = s - x % 3
    t[2] = x
    s = s + x
    s = s + x
    t[5] = x
    t[6] = x
    s = s - x % 3
    s = s - x % 3
    s = s - x % 3
    s = s + x
    w = (w + x) % 1000
    s = s - x % 3
    s = s - x % 3
    return x, s, w, t[1], t[16]
end
show(run())

--== CF_RD_fuzz_r4_7
local function relay(...)
    local t = table.pack(...)
    print(t.n, select("#", ...), ...)
    return table.unpack(t, 1, t.n)
end
local co = coroutine.create(function(...)
    local pending = table.pack(...)
    local saved = {}
    for i = 1, 4 do
        local before = pending
        saved[i] = function() return i, table.unpack(before, 1, before.n) end
        pending = table.pack(coroutine.yield(i, relay(table.unpack(before, 1, before.n))))
    end
    for _, f in saved do print(f()) end
    return relay(table.unpack(pending, 1, pending.n))
end)
print(coroutine.resume(co, false, nil, nil))
print(coroutine.resume(co, nil, 7, -3, false, nil, nil))
print(coroutine.resume(co, nil, nil, 7, -3, nil))
print(coroutine.resume(co, -3, nil))
print(coroutine.resume(co, 'x', -3, 7, false, -3, nil, nil))
print(coroutine.status(co))

--== CF_RD_fuzz_r3b_205
local LOG = {}
local function esc(s)
	local o = {}
	for i = 1, #s do
		local b = string.byte(s, i)
		o[i] = if b >= 32 and b < 127 and b ~= 92 then string.char(b) else "\\" .. b
	end
	return table.concat(o)
end
local function fmt(v)
	local t = type(v)
	if t == "number" then
		if v ~= v then
			return "nan"
		end
		return string.format("%.17g", v)
	elseif t == "string" then
		return "'" .. esc(v) .. "'"
	elseif t == "vector" then
		return string.format("v(%.9g,%.9g,%.9g)", v.x, v.y, v.z)
	elseif t == "table" then
		local id = rawget(v, "id")
		return if id ~= nil then "T" .. tostring(id) else "tbl"
	elseif t == "boolean" or t == "nil" then
		return tostring(v)
	end
	return t
end
local function log(...)
	local n = select("#", ...)
	local p = {}
	for i = 1, n do
		p[i] = fmt((select(i, ...)))
	end
	LOG[#LOG + 1] = table.concat(p, " ")
end
function glog(...)
	log(...)
end
local function T(x)
	log("T", x)
	return x
end
function GT(x)
	log("GT", x)
	return x
end
local function E(e)
	if type(e) == "table" then
		return rawget(e, "code") or "tbl"
	end
	return (string.gsub(tostring(e), "^[^\n]-:%d+: ", ""))
end
local function R(ok, ...)
	if ok then
		return ok, ...
	end
	return ok, E((...))
end
local D = {3, -2, 0.5, 7, 0, 10, -7, 2, 1, 4}
local SD = {"abc", "Hello", "", "x y", "a\0b", "end"}
local KC = 0
local function K(k)
	KC += 1
	log("K", k)
	return k
end
local MT = {}
local VID = 0
local function V(n)
	VID += 1
	return setmetatable({n = n, id = VID}, MT)
end
local function N(x)
	if type(x) == "table" then
		return rawget(x, "n")
	end
	return x
end
MT.__add = function(a, b) log("__add", N(a), N(b)) return V(N(a) + N(b)) end
MT.__sub = function(a, b) log("__sub", N(a), N(b)) return V(N(a) - N(b)) end
MT.__mul = function(a, b) log("__mul", N(a), N(b)) return V(N(a) * N(b)) end
MT.__div = function(a, b) log("__div", N(a), N(b)) return V(N(a) / N(b)) end
MT.__mod = function(a, b) log("__mod", N(a), N(b)) return V(N(a) % N(b)) end
MT.__idiv = function(a, b) log("__idiv", N(a), N(b)) return V(N(a) // N(b)) end
MT.__pow = function(a, b) log("__pow", N(a), N(b)) return V(N(a) ^ N(b)) end
MT.__unm = function(a) log("__unm", N(a)) return V(-N(a)) end
MT.__concat = function(a, b) log("__concat", N(a), N(b)) return tostring(N(a)) .. "&" .. tostring(N(b)) end
MT.__len = function(a) log("__len", N(a)) return 2 * N(a) end
MT.__eq = function(a, b) log("__eq", N(a), N(b)) return N(a) == N(b) end
MT.__lt = function(a, b) log("__lt", N(a), N(b)) return N(a) < N(b) end
MT.__le = function(a, b) log("__le", N(a), N(b)) return N(a) <= N(b) end
MT.__call = function(self, x, y) log("__call", N(self), x, y) return N(self) + (x or 0), "c" end
MT.__index = function(t, k) log("__index", k) if k == "dbl" then return 2 * rawget(t, "n") end return nil end
MT.__newindex = function(t, k, v) log("__newindex", k, v) rawset(t, k, v) end
MT.__iter = function(t)
	local i = 0
	return function()
		i += 1
		if i <= 3 then
			return i, rawget(t, "n") * i
		end
		return nil
	end
end
local BASEC = {greet = function(self, x) log("greet", rawget(self, "id"), x) return "hi" .. tostring(x) end, kind = "base"}
local MIDC = setmetatable({mid = function(self) return "mid" end}, {__index = BASEC})
local FNC = setmetatable({}, {__index = function(t, k) log("FNC.__index", k) return MIDC[k] end})
local function C(id)
	return setmetatable({id = id}, {__index = FNC})
end
local BASE = D[2] + D[4]
local ACC = 0
local TBL = {}
local CL = {}
local CT = {0, 0, 0}
local CS = {s = ""}
local function BUMP(d)
	ACC += d
	return ACC
end
local g1 = D[8]
local g2 = D[8]
local g3 = D[4]
local g4 = D[9]
local gs5 = SD[2]
local go6 = V(D[2])
local go7 = V(D[4])
local function h8(h8_a)
	local t9 = {h8_a, h8_a, h8_a + h8_a}
	return #t9 + t9[2]
end
local h10 = function(h10_a, h10_b, h10_c)
	return (h8(h10_a) - 0.5)
end
local function h11(h11_a, h11_b)
	return h10(0.5, h11_b, h11_a) * 2 - h10((-2.25 * h11_a), (-1 - h11_b), 0)
end
local function h12(h12_a, h12_b, h12_c)
	return h12_a * 2 + BASE
end
local h13 = function(h13_a)
	local s14 = h12(h13_a, h11(h13_a, h13_a), -1)
	for i15 = 1, 1 do
		s14 = (s14 + h13_a * i15) % 1000
	end
	return s14
end
local function h16(h16_a, h16_b, h16_c)
	local t17 = {h16_a, h16_b, h16_a + h16_b}
	return #t17 + t17[2]
end
local function h18(h18_a, h18_b)
	return h18_a .. "-" .. string.rep("ab", h18_b % 3)
end
local function h19(h19_a, h19_b)
	local s20 = h19_a
	for i21 = 1, 2 do
		s20 = (s20 + h19_a * i21) % 1000
		if s20 > 20 then
			break
		end
	end
	return s20
end
local function h22(h22_a, h22_b)
	return h22_a .. "-" .. string.rep("ab", h22_b % 3)
end
local function h23(h23_a, h23_b)
	return h23_a > h23_b
end
log(vector.magnitude(vector.create(3, 4, 0)), string.char(72, 105), select(2, h8(g2), go6.n, 7))
log(tonumber(gs5), bit32.countlz(2), math.exp(2 % 3))
local v24 = h10(3, (h16((0b101 // 7), (g3 + 1), g3) // 0.5), h16(g2, g2, 0.5))
local ok25, e26 = pcall(function(z) return z.field.deep end, {})
log(ok25, E(e26))
log((v24 % 0.5), h18(h18(gs5, #gs5), v24))
v24, g3 = g3, -0
log(v24, g3)
local function main1(a, b, c, s)
	local h27 = function(h27_a)
		local t28 = {h27_a, h27_a, h27_a + h27_a}
		return #t28 + t28[2]
	end
	local function h29(h29_a, h29_b, h29_c)
		return {h29_a, nil, h29_b}
	end
	log(#gs5, h23((h12(0.5, h27(7), 0) % 4), v24), tostring((g3 + g2)))
	do
		if h16(h12(a, g2, a), h10(a, 7, g3), c) >= g1 then
			local v30 = h8(1) + (if T(h16(g3, g3, c) > (if v24 ~= v24 then 100 else b)) then go6.n else b)
		elseif GT(#s) < h11(g2, 1e3) then
		else
			for i31 = 1, math.min(0, 4), 2 do
				local c33 = i31 * 2
				CL[#CL + 1] = function() c33 += 1 return c33 end
				local t32 = table.create(1, math.sign(h8(7)))
				t32[3] = nil
				local t32b = table.move(t32, 1, 1, 2, table.clone(t32))
				log(#t32, #t32b, t32b[1], t32b[2], table.isfrozen(t32))
				table.clear(t32)
				log(#t32, next(t32) == nil)
			end
		end
		for k34, x35 in ipairs({#gs5, (T(g2 > a) and a or bit32.band(math.floor(1e-3) % 256, 0x0f)), 3, 4}) do
			log("it", k34, x35)
			if h27(c) < (if h23((-1 * k34), 2) then (h12(x35, 7, 1_000) + (g3 % 3)) else 0b101) then
				local v36 = h12((#s - h13(2)), h8(v24), k34) * h8(a)
			elseif (go7.n - (-2.25 * h27(g3, "extra"))) ~= math.min(h8(0), math.sign((k34 <= c and x35 or 12.75)), 3) then
				log(h23(h13(b), c), rawequal(h12(h12(0.5, x35, b), g1, go6.n), h13((-a + a))), '--[[c')
				log(h23(-1, b), b, ((math.round(-g4 / 3) - a) % 0.5))
			end
		end
	end
	local v37 = (h27(c) < (b >= c and -2.25 or 0b101) and g4 or h8(g1))
	if not h23(12.75, g4) then
		for k38, x39 in {c, h19(g1, h16(v24, b, -1))} do
			log("it", k38, x39)
			local w40 = 0
			while w40 < 3 and h23(k38, v37) do
				w40 += 1
				local b41 = h23(math.ceil(go7.n / 2), 0)
				log(b41)
				if h10((if not (T(b > 1_000)) then ((k38 > k38 and w40 or 0xff) % 7) else (-3.14159 - h16(g3, g2, g2))), v37, k38) >= h10(x39, v24, g2) then
				else
					log("else", #s)
				end
			end
			b -= k38
			b %= 997
		end
	elseif h23(go6.n, g2) and h16((a - a), g4, 7) <= -(-0) then
		local v42 = h11(0, g3)
		log(h10(1e3, g2, 1e3), [=[0x10]=], a == go7.n)
		for i43 = 1, 0 do
			do
				local function h44(h44_a, h44_b)
					return GT(h44_a) - h44_b
				end
				log(h44(g3, 3.14159))
				local b45 = h23((select("#", (h23(a, v37) and go6.n or (5 + a)), h13((g1 // 2)))), v37)
				log(b45)
				if h23(c, h12(h10(g3, b, g3), v37, 12.75)) or s ~= string.reverse((go7 .. [==[and]==])) then
					continue
				end
			end
			local v46 = b
		end
	elseif h23(g3, g1) then
		log(h22(h22(h22("`tick`", v37), h8(0)) .. h22(h18(gs5, g3), h27(g4)), h16(g2, (if not (v24 == 1e-3) then h16(v24, 0, g4) else (g2 - g2)), v37, "extra")), v24)
	elseif h11(v24, 2) < c then
		local function rec47(n)
			if not (n > 0) then
				return 0
			end
			return n + rec47(n - 1)
		end
		log(rec47(4 % 6), rec47(3))
	end
	local w48 = 0
	while w48 < 1 and h23(c, g4) do
		w48 += 1
		do
			local h49 = function(h49_a, h49_b)
				local t50 = {h49_a, h49_b, h49_a + h49_b}
				return #t50 + t50[2]
			end
			log(h49(-1, g1))
			log(h49(v24, 0.5))
			local t51 = {}
			t51["k1"] = go6.n
			t51[#t51 + 1] = h27(g3)
			t51[#t51 + 1] = (h16(g3, a, 2) - h13(b))
			log(#t51, t51[1], t51[3], t51.k1, t51.k2)
		end
		local v52 = v37
		h18(h18(s, c), 7)
	end
	for i53 = 1, 0 do
		local c55 = i53 * 2
		CL[#CL + 1] = function() c55 += 1 return c55 end
		local v54 = h13(v37) * h8(1)
		b, v54 = math.abs(h11(g3, 7)), b + v54
		log(b, v54)
	end
	return 1e3
end
log("main1", R(pcall(main1, D[8], D[3], D[2], SD[2])))
log("main1", R(pcall(main1, D[6], D[1], D[7], SD[4])))
log("main1", R(pcall(main1, D[8], D[2], D[10], SD[2])))
for i = 1, #CL do
	log("CL", i, CL[i](i))
end
log("end", ACC, KC, #TBL, CT[1], CT[2], CT[3], CS.s)
print(table.concat(LOG, "\n"))

--== CF_RD_fuzz_r1_135
local Lg = {}
local function log(...)
	local n = select('#', ...)
	local t = {}
	for i = 1, n do t[i] = tostring((select(i, ...))) end
	Lg[#Lg + 1] = table.concat(t, ' ')
end
local F = {}
local O = {v = 0}
function O:add(x) self.v += x return self end
local function h1(a)
	if a > 5 then return a - 1 end
	return a * 2 + 2
end
local function h2(a)
	if a > 3 then return a - 1 end
	return a * 2 + 2
end
local function m3(a, ...)
	if a % 2 == 0 then return a, nil, ... end
	return a + 1, ...
end
local v4 = -3
log(v4)
local g5 = 0
repeat
	g5 += 1
	local u6 = g5 * 3
	F[#F + 1] = function() return u6 end
	if (g5 > v4) and (u6 > 0) then
		if (7 <= -2) and (u6 > 1) then
			local t7 = {nil, nil, 8, [2] = v4}
			t7[#t7 + 1] = g5
			log(#t7, t7.k1, t7[2])
			log(if g5 ~= v4 then g5 else g5)
			local v8 = if (g5 >= (v4 + 4)) == (4 % 2 == 0) then g5 else 8
		elseif not (g5 <= (select('#', m3(g5)))) or u6 == 3 then
			F[#F + 1] = function() u6 += 1 return u6 end
			local t9 = {m3(1)}
			log(#t9, t9.k1, t9[2])
			log(2)
		else
			u6 += g5
			local t10 = {nil, m3(2)}
			log(#t10, t10.k1, t10[2])
			u6 += (u6 * 3)
		end
		local t11 = {}
		t11["k3"] = h2(u6)
		t11["k2"] = (g5 - 2)
		log(#t11, t11.k1, t11[2])
		F[#F + 1] = function() return u6 end
	else
		do
			local v4 = v4 + 1
			log(`s{v4}`)
			F[#F + 1] = function() return v4 end
		end
		for k12, x13 in {h2(v4), (v4 - 2), v4} do
			F[#F + 1] = function() u6 += 1 return u6 end
		end
	end
	do
		local u6 = u6 + 1
		log(`s{u6}`)
		F[#F + 1] = function() return u6 end
	end
	if 7 == g5 then
		log((g5 + 4))
		log(g5)
	end
	if (g5 ~= 4) == (g5 % 2 == 0) then
		break
	end
	local function f14(p15)
		for j = 1, 3 do
			local q = p15 + j
			F[#F + 1] = function() return q end
			if q % 3 == 0 then return q, j end
		end
		return p15
	end
	local v16 = f14(h2(v4))
	log(f14((select('#', m3(g5)))))
	if v4 > v16 then
		local t17 = {[3] = v4, k3 = 3, nil}
		t17[5] = u6
		t17[#t17 + 1] = (g5 * 3)
		log(#t17, t17.k1, t17[2])
		local v18 = 2
		do
			local v4 = v4 + 1
			log(`s{v4}`)
			F[#F + 1] = function() return v4 end
		end
		if v18 ~= (v16 % 1) then
			v18 = (((select('#', m3(v16))) > (select('#', m3(3)))) and (2 > 2)) and g5 or 7
			local t19 = {v4, k2 = v18, [5] = g5, k2 = v16, m3(2)}
			log(#t19, t19.k1, t19[2])
			if 3 > (v16 - 5) then
				break
			end
		else
			v18 = #{m3(5)}
		end
	else
		do
			local v4 = v4 + 1
			log(`s{v4}`)
			F[#F + 1] = function() return v4 end
		end
		if ((v16 + 3) > (g5 % 2)) and (g5 > 3) then
			break
		end
		F[#F + 1] = function() v16 += 1 return v16 end
		local function f20(p21)
			for j = 1, 3 do
				local q = p21 + j
				F[#F + 1] = function() return q end
				if q % 2 == 0 then return q, j end
			end
			return p21
		end
		local v22 = f20(h1(u6))
		log(f20(g5))
	end
	v4 = v16
until g5 >= 3 or u6 > 14
F[#F + 1] = function() v4 += 1 return v4 end
local t23 = {}
t23["k1"] = v4
t23[4] = v4
t23[#t23 + 1] = v4
log(#t23, t23.k1, t23[2])
local g24 = 0
repeat
	g24 += 1
	local u25 = g24 * 3
	local v26 = if h2(v4) ~= 9 then u25 else v4
	if v26 > u25 then
		break
	end
until g24 >= 1 or u25 > 12
local g27 = 0
while g27 < 4 do
	g27 += 1
	O:add((select('#', m3(g27)))):add(v4)
	log(O.v)
	F[#F + 1] = function() return v4 end
	F[#F + 1] = function() return v4 end
	local function f28(p29)
		for j = 1, 3 do
			local q = p29 + j
			F[#F + 1] = function() return q end
			if q % 4 == 0 then return q, j end
		end
		return p29
	end
	local v30 = f28(5)
	log(f28((select('#', m3(v4)))))
	v30 += g27
	local v31, v32 = m3(4)
	v31 = v31 or 0
	v32 = v32 or 0
	log(select('#', m3(v30)), m3(-3))
end
local v33 = if (v4 > v4) == (v4 % 2 == 0) then 7 else (select('#', m3(v4)))
local v34, v35 = m3((select('#', m3(v4))))
v34 = v34 or 0
v35 = v35 or 0
log(select('#', m3(v4)), m3(v4))
local v36 = v35
F[#F + 1] = function() return v34 end
if (v4 == h2(3)) and (2 > 2) then
	local v37 = h2(4)
	local function f38(p39)
		for j = 1, 3 do
			local q = p39 + j
			F[#F + 1] = function() return q end
			if q % 2 == 0 then return q, j end
		end
		return p39
	end
	local v40 = f38((select('#', m3(4))))
	log(f38(v36))
	v40 += (select('#', m3(v36)))
	local g41 = 0
	while g41 < 3 do
		g41 += 1
		v34 += v40
		for i42 = 0, 2, -1 do
			local c43 = i42 * 2
			F[#F + 1] = function() c43 += i42 return c43 end
			F[#F + 1] = function() return v36 end
		end
	end
	local g44 = 0
	while g44 < 1 do
		g44 += 1
		do
			local v4 = v4 + 1
			log(`s{v4}`)
			F[#F + 1] = function() return v4 end
		end
		local t45 = {v36, v36}
		t45[#t45 + 1] = 4
		t45[3] = v4
		log(#t45, t45.k1, t45[2])
		for i46 = 1, -1, -1 do
			local v47 = -2
		end
		if v35 == v37 then
			continue
		end
	end
	for k48, x49 in {v35, (select('#', m3(v4))), h1(5)} do
		local g50 = 0
		while g50 < 3 do
			g50 += 1
			local v51 = h2(v40)
			v33 += x49
		end
		for k52, x53 in {-1, h2(v40), k48} do
			local t54 = {(select('#', m3(0))), nil, v35, [6] = v37}
			log(#t54, t54.k1, t54[2])
			F[#F + 1] = function() v36 += 1 return v36 end
		end
	end
else
	local function f55(p56)
		for j = 1, 3 do
			local q = p56 + j
			F[#F + 1] = function() return q end
			if q % 2 == 0 then return q, j end
		end
		return p56
	end
	local v57 = f55(-3)
	log(f55(v4))
	local g58 = 0
	repeat
		g58 += 1
		local u59 = g58 * 3
		F[#F + 1] = function() return u59 end
		O:add(v36):add(g58)
		log(O.v)
	until g58 >= 4 or u59 > 14
	local g60 = 0
	repeat
		g60 += 1
		local u61 = g60 * 3
		for i62 = 0, 2 do
			local c64 = i62 * 2
			F[#F + 1] = function() c64 += i62 return c64 end
			local v63 = if i62 < v4 then (v4 % 2) else -1
		end
		local t65 = {[6] = v4, (select('#', m3(0))), nil, v57}
		log(#t65, t65.k1, t65[2])
		log(v35)
		for k66, x67 in {(select('#', m3(3))), h1(4), v34} do
			if v4 == v34 then
				continue
			end
			F[#F + 1] = function() return v34 end
			log(if ((v35 % 5) <= k66) and (0 > 2) then u61 else (select('#', m3(k66))))
		end
	until g60 >= 4 or u61 > 9
end
local t68 = {h2(5), h2(v33), k2 = v36}
t68[#t68 + 1] = v36
log(#t68, t68.k1, t68[2])
if ((select('#', m3(1))) >= v35) and (v34 > 1) then
	v34 = if (v34 == v36) == (v4 % 2 == 0) then 0 else h2(4)
	local v69 = if (v35 <= (v33 + 2)) == (v36 % 2 == 0) then 8 else v33
	local g70 = 0
	while g70 < 2 do
		g70 += 1
		local function f71(p72)
			for j = 1, 3 do
				local q = p72 + j
				F[#F + 1] = function() return q end
				if q % 4 == 0 then return q, j end
			end
			return p72
		end
		local v73 = f71(0)
		log(f71(v69))
		log(#{k2 = h1(v34), k1 = v33, k2 = g70, [1] = (g70 + 2), k2 = v4})
		if not ((select('#', m3(v35))) < 7) or v36 == 2 then
			break
		end
		do
			local v33 = v33 + 1
			log(`s{v33}`)
			F[#F + 1] = function() return v33 end
		end
	end
	do
		local v36 = v36 + 1
		log(`s{v36}`)
		F[#F + 1] = function() return v36 end
	end
elseif 9 == (v33 + 2) then
	for i74 = 0, 0, 2 do
		local c76 = i74 * 2
		F[#F + 1] = function() c76 += i74 return c76 end
		local t75 = {nil, nil, (select('#', m3(i74))), k3 = v35, k3 = -1}
		t75["k1"] = v33
		t75[#t75 + 1] = v33
		log(#t75, t75.k1, t75[2])
		v4 = #{v4}
	end
	local g77 = 0
	while g77 < 1 do
		g77 += 1
		local g78 = 0
		repeat
			g78 += 1
			local u79 = g78 * 3
			if (4 == 1) == (3 % 2 == 0) then
				break
			end
			local v80 = #{h1(5), v34, [6] = (select('#', m3(v36)))}
		until g78 >= 3 or u79 > 9
		local function f81(p82)
			for j = 1, 3 do
				local q = p82 + j
				F[#F + 1] = function() return q end
				if q % 2 == 0 then return q, j end
			end
			return p82
		end
		local v83 = f81(v34)
		log(f81((g77 + 1)))
	end
	do
		local v4 = v4 + 1
		log(`s{v4}`)
		F[#F + 1] = function() return v4 end
	end
	local t84 = {}
	t84[#t84 + 1] = 5
	t84["k3"] = 4
	log(#t84, t84.k1, t84[2])
	v33 += v36
	local v85 = (not ((select('#', m3(v4))) ~= v4) or 4 == 2) and 8 or 3
elseif not (1 <= (v35 + 4)) or 3 == 1 then
	for k86, x87 in {-1, v36, 3} do
		for k88, x89 in {v36, v4, h1(v4)} do
			v34 += (select('#', m3(3)))
		end
	end
	if not (v34 >= h1(5)) or v35 == 1 then
		local v90, v91 = m3(6)
		v90 = v90 or 0
		v91 = v91 or 0
		log(select('#', m3(v4)), m3(8))
		F[#F + 1] = function() return v34 end
		v36 += h2(5)
		local function f92(p93)
			for j = 1, 3 do
				local q = p93 + j
				F[#F + 1] = function() return q end
				if q % 3 == 0 then return q, j end
			end
			return p93
		end
		local v94 = f92(7)
		log(f92(v36))
	elseif v35 > (v36 + 2) then
		O:add(v34):add(4)
		log(O.v)
		local v95, v96 = m3((v34 * 3))
		v95 = v95 or 0
		v96 = v96 or 0
		log(select('#', m3(v95)), m3(v36))
	end
	for i97 = 2, 1, 2 do
		local c98 = i97 * 2
		F[#F + 1] = function() c98 += i97 return c98 end
		v35 += 9
		do
			local v36 = v36 + 1
			log(`s{v36}`)
			F[#F + 1] = function() return v36 end
		end
	end
	local t99 = {v33, 1, [3] = (v34 * 5)}
	t99[5] = -3
	t99["k3"] = v34
	t99[3] = (v4 + 1)
	log(#t99, t99.k1, t99[2])
	do
		local v4 = v4 + 1
		log(`s{v4}`)
		F[#F + 1] = function() return v4 end
	end
end
for i = 1, #F do
	log('F', i, F[i]())
end
for i = 1, #F do
	log('G', i, F[i]())
end
print(table.concat(Lg, '\n'))

--== CF_RD_fuzz_r1_1
local Lg = {}
local function log(...)
	local n = select('#', ...)
	local t = {}
	for i = 1, n do t[i] = tostring((select(i, ...))) end
	Lg[#Lg + 1] = table.concat(t, ' ')
end
local F = {}
local O = {v = 0}
function O:add(x) self.v += x return self end
local function h1(a)
	if a > 4 then return a - 1 end
	return a * 2 + 0
end
local function m2(a, ...)
	if a % 2 == 0 then return a, nil, ... end
	return a + 1, ...
end
local v3 = h1(5)
for k4, x5 in {v3, v3, v3} do
	local t6 = {}
	t6[4] = h1(1)
	t6["k1"] = v3
	t6[#t6 + 1] = k4
	log(#t6, t6.k1, t6[2])
	local t7 = {nil, k4, (v3 * 2)}
	t7["k1"] = (x5 + 2)
	t7["k3"] = x5
	t7[#t7 + 1] = (k4 - 3)
	log(#t7, t7.k1, t7[2])
	for i8 = 4, 2, -1 do
		do
			local v3 = v3 + 1
			log(`s{v3}`)
			F[#F + 1] = function() return v3 end
		end
	end
	for k9, x10 in {(v3 % 4), 3, -3} do
		F[#F + 1] = function() return x5 end
		local g11 = 0
		repeat
			g11 += 1
			local u12 = g11 * 3
			F[#F + 1] = function() return u12 end
			local v13 = #{4, nil, x5, (select('#', m2(1)))}
			local v14 = (k9 % 5)
			F[#F + 1] = function() v13 += 1 return v13 end
		until g11 >= 1 or u12 > 10
		local v15 = (k4 - 4)
		local v16 = 6
	end
	local g17 = 0
	while g17 < 4 do
		g17 += 1
		if ((k4 + 5) ~= v3) and (v3 > 3) then
			break
		end
	end
	local v18 = k4
	v18 += x5
end
if (v3 >= 4) and (v3 > 2) then
	local t19 = {nil, [6] = (v3 % 1), m2(v3)}
	t19[#t19 + 1] = 5
	t19[#t19 + 1] = (v3 - 5)
	t19["k1"] = (select('#', m2(3)))
	log(#t19, t19.k1, t19[2])
	local v20 = v3
	local v21 = v3
	for i22 = 1, 1, -1 do
		local c23 = i22 * 2
		F[#F + 1] = function() c23 += i22 return c23 end
		log(((v3 - 5) == h1(5)) and i22 or v21)
		v3 += (select('#', m2(i22)))
		v21 += 1
	end
else
	for k24, x25 in {(select('#', m2(v3))), v3, v3} do
		local v26 = #{[5] = k24}
		if (v26 <= (x25 % 5)) and (0 > 1) then
			v26 = x25
		elseif not ((x25 * 3) > -2) or 4 == 3 then
			local v27 = v26
		elseif (v26 > k24) and (3 > 0) then
			v26 += x25
			F[#F + 1] = function() return x25 end
			local v28 = v3
		end
		for i29 = -1, 4 do
			local c31 = i29 * 2
			F[#F + 1] = function() c31 += i29 return c31 end
			local t30 = {}
			log(#t30, t30.k1, t30[2])
		end
	end
	local function f32(p33)
		for j = 1, 3 do
			local q = p33 + j
			F[#F + 1] = function() return q end
			if q % 3 == 0 then return q, j end
		end
		return p33
	end
	local v34 = f32((v3 * 4))
	log(f32(-2))
	local t35 = {[1] = v3, [6] = (select('#', m2(v34))), v3, [5] = h1(v34), [3] = v3}
	t35["k1"] = v34
	log(#t35, t35.k1, t35[2])
	v34 = 1
	local v36 = v34
	for i37 = 0, 2 do
		if v34 > -2 then
			break
		end
	end
	v3 = (v34 < h1(1)) and -2 or (v36 - 2)
end
log(#{[1] = (v3 - 2), k3 = v3})
local t38 = {[4] = (v3 + 2), m2(3)}
t38[#t38 + 1] = h1(v3)
t38["k2"] = v3
t38[5] = 6
log(#t38, t38.k1, t38[2])
for i = 1, #F do
	log('F', i, F[i]())
end
for i = 1, #F do
	log('G', i, F[i]())
end
print(table.concat(Lg, '\n'))

--== CF_RD_fuzz_r3b_100
local LOG = {}
local function esc(s)
	local o = {}
	for i = 1, #s do
		local b = string.byte(s, i)
		o[i] = if b >= 32 and b < 127 and b ~= 92 then string.char(b) else "\\" .. b
	end
	return table.concat(o)
end
local function fmt(v)
	local t = type(v)
	if t == "number" then
		if v ~= v then
			return "nan"
		end
		return string.format("%.17g", v)
	elseif t == "string" then
		return "'" .. esc(v) .. "'"
	elseif t == "vector" then
		return string.format("v(%.9g,%.9g,%.9g)", v.x, v.y, v.z)
	elseif t == "table" then
		local id = rawget(v, "id")
		return if id ~= nil then "T" .. tostring(id) else "tbl"
	elseif t == "boolean" or t == "nil" then
		return tostring(v)
	end
	return t
end
local function log(...)
	local n = select("#", ...)
	local p = {}
	for i = 1, n do
		p[i] = fmt((select(i, ...)))
	end
	LOG[#LOG + 1] = table.concat(p, " ")
end
function glog(...)
	log(...)
end
local function T(x)
	log("T", x)
	return x
end
function GT(x)
	log("GT", x)
	return x
end
local function E(e)
	if type(e) == "table" then
		return rawget(e, "code") or "tbl"
	end
	return (string.gsub(tostring(e), "^[^\n]-:%d+: ", ""))
end
local function R(ok, ...)
	if ok then
		return ok, ...
	end
	return ok, E((...))
end
local D = {3, -2, 0.5, 7, 0, 10, -7, 2, 1, 4}
local SD = {"abc", "Hello", "", "x y", "a\0b", "end"}
local KC = 0
local function K(k)
	KC += 1
	log("K", k)
	return k
end
local MT = {}
local VID = 0
local function V(n)
	VID += 1
	return setmetatable({n = n, id = VID}, MT)
end
local function N(x)
	if type(x) == "table" then
		return rawget(x, "n")
	end
	return x
end
MT.__add = function(a, b) log("__add", N(a), N(b)) return V(N(a) + N(b)) end
MT.__sub = function(a, b) log("__sub", N(a), N(b)) return V(N(a) - N(b)) end
MT.__mul = function(a, b) log("__mul", N(a), N(b)) return V(N(a) * N(b)) end
MT.__div = function(a, b) log("__div", N(a), N(b)) return V(N(a) / N(b)) end
MT.__mod = function(a, b) log("__mod", N(a), N(b)) return V(N(a) % N(b)) end
MT.__idiv = function(a, b) log("__idiv", N(a), N(b)) return V(N(a) // N(b)) end
MT.__pow = function(a, b) log("__pow", N(a), N(b)) return V(N(a) ^ N(b)) end
MT.__unm = function(a) log("__unm", N(a)) return V(-N(a)) end
MT.__concat = function(a, b) log("__concat", N(a), N(b)) return tostring(N(a)) .. "&" .. tostring(N(b)) end
MT.__len = function(a) log("__len", N(a)) return 2 * N(a) end
MT.__eq = function(a, b) log("__eq", N(a), N(b)) return N(a) == N(b) end
MT.__lt = function(a, b) log("__lt", N(a), N(b)) return N(a) < N(b) end
MT.__le = function(a, b) log("__le", N(a), N(b)) return N(a) <= N(b) end
MT.__call = function(self, x, y) log("__call", N(self), x, y) return N(self) + (x or 0), "c" end
MT.__index = function(t, k) log("__index", k) if k == "dbl" then return 2 * rawget(t, "n") end return nil end
MT.__newindex = function(t, k, v) log("__newindex", k, v) rawset(t, k, v) end
MT.__iter = function(t)
	local i = 0
	return function()
		i += 1
		if i <= 3 then
			return i, rawget(t, "n") * i
		end
		return nil
	end
end
local BASEC = {greet = function(self, x) log("greet", rawget(self, "id"), x) return "hi" .. tostring(x) end, kind = "base"}
local MIDC = setmetatable({mid = function(self) return "mid" end}, {__index = BASEC})
local FNC = setmetatable({}, {__index = function(t, k) log("FNC.__index", k) return MIDC[k] end})
local function C(id)
	return setmetatable({id = id}, {__index = FNC})
end
local BASE = D[2] + D[4]
local ACC = 0
local TBL = {}
local CL = {}
local CT = {0, 0, 0}
local CS = {s = ""}
local function BUMP(d)
	ACC += d
	return ACC
end
local g1 = D[7]
local g2 = D[6]
local gs3 = SD[4]
local go4 = V(D[9])
local go5 = V(D[2])
local function h6(h6_a)
	return {h6_a, nil, h6_a}
end
local function h7(h7_a, h7_b, h7_c)
	return "<" .. tostring(h7_a) .. ">"
end
local function h8(h8_a)
	h8_a = h8_a + 1
	if h8_a > 5 then
		h8_a = h8_a % 3
	end
	return h8_a * h8_a
end
local function h9(h9_a, h9_b)
	TBL[#TBL + 1] = h9_a
	if #TBL > 3 then
		table.remove(TBL, 1)
	end
end
local function h10(h10_a, h10_b)
	glog("h10", h10_a, h10_b)
end
local function h11(h11_a, h11_b, h11_c)
	return (h11_c ~= h11_c and h11_a or h11_a) + h11_a
end
local function h12(h12_a)
	glog("h12", h12_a, h12_a)
end
local function h13(h13_a, h13_b)
	return T(h13_a) + T(h13_b)
end
local function h14(h14_a, h14_b)
	return h14_a > h14_b
end
local t15 = {}
for i16 = 1, 6 do
	if i16 % 3 ~= 0 then
		t15[i16] = i16 * (-100 / 2)
	end
end
log(#t15, select("#", table.unpack(t15)))
for k, v in ipairs(t15) do log("ip", k, v) end
if 2^10 >= GT(h13(math.abs(g1), 3)) then
	local t17 = {1, 2, 3}
	t17[1], t17[4 % 3 + 1] = t17[3], 1e-3
	log(t17[1], t17[2], t17[3])
elseif h11(g1, g1, 1) > h13(math.min((if g1 >= g1 then 2^10 else 10), 7, 3), 2) then
	do
		local v18 = ((h13(g1, h11(2, g2, g2)) // 3) / 2)
		local w19 = 0
		while w19 < 2 and h14(g1, -h8(v18)) do
			w19 += 1
			local v20 = h13(w19, 7)
		end
	end
	local v21 = g2
elseif h14(g1, (0.1 / 4)) then
	log(vector.create(1, select("#", 1, 2, 1), 3).y, vector.magnitude(vector.create(3, 4, 0)))
	local v22 = -g2
elseif h14(g1, g1) then
else
	local t23 = {1, 2, 3}
	t23[1], t23[5 % 3 + 1] = t23[3], (0.2 - h11(g1, g1, g1))
	log(t23[1], t23[2], t23[3])
	local v24 = h11(g2, g1, ((gs3 < "\0" and 0 < g2) and g2 or g2))
	for i25 = 1, math.min(1, 4) do
		local c27 = i25 * 2
		CL[#CL + 1] = function() c27 += 1 return c27 end
		log(bit32.lshift(math.floor(g1) % 3, 30), bit32.replace(math.floor(g1) % 3, 3, 4, 2), -vector.create(math.floor(g1) % 3, 0, 1), bit32.extract(math.floor(g1) % 3, 0, 2), bit32.rrotate(math.floor(g1) % 3, 1))
		h10(v24, i25)
		local v26 = #gs3
	end
	local t28 = {(if g2 < v24 then (v24 * g2) else g2)}
	table.insert(t28, h11(g1, v24, v24))
	table.sort(t28, function(p, q) return p > q end)
	log(#t28, table.concat(t28, " "), table.unpack(t28))
end
local t29 = {1, 2, 3}
t29[1], t29[#gs3 % 3 + 1] = t29[3], g1
log(t29[1], t29[2], t29[3])
if h14(255, g1) then
	local v30 = h7(7, (h11(math.fmod(g2, 3), g1, g1) + g1), g1)
	h12((h13(-g1, g2) % 2))
elseif h14(g1, (h11(1024, 1024, math.ceil(g2 / 2)) + (h8(g1) % 3))) and h14(h13(#gs3, 7), (h11(g2, g2, -1) * g1)) then
	local w31 = 0
	while w31 < 2 and h14(2, h11(g1, (-2.25 % 7), h11(g2, g2, -1, K(2)))) do
		w31 += 1
		local w32 = 0
		repeat
			w32 += 1
			local u33 = w32 * 2
			local function rec34(n)
				if not (n > 0) then
					return 0
				end
				return n + rec34(n - 1)
			end
			log(rec34(#gs3 % 6), rec34(3))
		until u33 >= 5
		local function rec35(n)
			if not (n > 0) then
				return 0
			end
			return n + rec35(n - 1)
		end
		log(rec35(#gs3 % 6), rec35(3))
		log(`\n{(if -3 < g2 then (g1 % 3) else h8(g2)) == (if not h14(g2, g2) then (if g2 < 12.75 then g2 else g2) else (0 / 7))}\`{h8(h13(g2, w31))}--{g2}`)
		log(w31, tostring((h8(g2) % 4)))
	end
	log("abc", '\xe8\x11W\x01\\', "abc" .. '\xe8\x11W\x01\\', #("abc" .. '\xe8\x11W\x01\\'), "abc" < '\xe8\x11W\x01\\', "abc" == '\xe8\x11W\x01\\')
	local v36 = h13(g2, h8(go4.n)) + 1024
	for i37 = 3, 1, -1 do
		if h14(-1, 3) or go4 >= go4 then
			log(-v36 // 0.5, 1 / (v36 * 0))
			v36 -= 2
			v36 = v36 % 1000
			log(v36)
		elseif g1 < h13((-2^10 - go4.n), ((g1 == g1 and i37 or g1) + h8(1e3))) then
			log((go5 .. '\208\xb4\xd0\xb0') .. gs3, ((not h14(i37, (1 % -3)) or h14(0.5, g1)) and i37 or i37), ((if g1 >= bit32.band(math.floor(1e3) % 256, 0x0f) then 0 else -(if v36 <= g2 then v36 else -1)) - math.min(v36, h11(0.5, v36, v36), 3)), #gs3)
			log(#go4, go4 == go4, go4 ~= go4, go4 < go4, go4 <= go4, go4 > go4, go4 >= go4, rawequal(go4, go4))
		elseif h14(g2, -1) then
			local ok38, e39 = pcall(function(z) return z.field.deep end, {})
			log(ok38, E(e39))
			v36 = if ((if h14(g2, 0) then go5.n else g2) - h13(v36, g1)) ~= h8(g1) then h8(((if v36 <= g1 then g1 else i37) // -2)) else v36
		elseif h11((-3 * math.ceil(h11(-1, -0, g2) / 2)), 7, g1) == go4.n then
			local t40 = {}
			for i41 = 1, 2 do
				if i41 % 3 ~= 0 then
					t40[i41] = i41 * 1_000
				end
			end
			log(#t40, select("#", table.unpack(t40)))
			for k, v in ipairs(t40) do log("ip", k, v) end
			local w42 = 0
			while w42 < 2 do
				w42 += 1
				local v43 = h8(h13(g2, 2)) - 1e-3
				log(rawequal(h7(h8(i37), g1, i37), h7(h8(i37), g1, i37)), bit32.replace(0, 3, 4, 2))
			end
		end
		log(gs3)
	end
elseif h14(g1, g1) then
	local v44 = h11(h13(go4.n, g1), h8((g1 == g1 and 0xff or 1), T(0)), g2)
elseif h14(h11(g2, 3, ((if g1 <= g2 then g1 else g2) + g2)), -h8((g2 < g2 and g1 or g1))) or gs3 <= string.rep(gs3, 0 % 3) then
else
	h10((g2 - g1), 1)
end
log((rawequal(12.75, math.round((g1 <= 0.5 and g2 or 0.5) / 3)) and GT(h11(7, 3, g2)) or g1), rawequal(0x10, #gs3), h11(T(g1), g1, g1), T(h8(1) > (if h14(math.min(12.75, 0.2, 3), g2) then g1 else #gs3)))
local function main1(a, b, c, s)
	local function h45(h45_a, h45_b)
		if (rawequal(h45_b, -2.25) or T(h45_a > h45_a)) then
			return (if h45_b == h45_a then (5 == -2.25 and 1 or h45_b) else h11(1, h45_a, h45_a))
		end
		return (h45_b // 3)
	end
	h10(c, 2)
	h6(0.5)
	CT[K(2)] *= 2
	log(CT[1], CT[2], CT[3])
	local w46 = 0
	repeat
		w46 += 1
		local u47 = w46 * 2
		local b48 = h14(c, g2)
		log(b48)
	until u47 >= 6
	log(-vector.create(0, 0, 1), string.byte(gs3, 1))
	for i49 = 1, math.min(1, 4) do
		h9((h14(i49, h13(12.75, g1)) and h8(a) or h45(1e-3, (g2 / -3))), 0)
		local v50 = (if -2.25 >= 1e3 then (1.5 * h8((1e-3 // 7))) else math.max(h8(b), h13(a, 2)))
	end
	local t51 = {1, 2, 3}
	t51[1], t51[0 % 3 + 1] = t51[3], go5.n
	log(t51[1], t51[2], t51[3])
	log("\xC3\169\195\xA0", "nil", "\xC3\169\195\xA0" .. "nil", #("\xC3\169\195\xA0" .. "nil"), "\xC3\169\195\xA0" < "nil", "\xC3\169\195\xA0" == "nil")
	h7(math.floor(h8(h11(a, b, 1_000))), h13(h8(h13(g1, a)), 0.5), a)
	local t52 = {}
	t52["k2"] = g2
	t52["k3"] = a
	t52[#t52 + 1] = go4.n
	log(#t52, t52[1], t52[3], t52.k1, t52.k2)
	return h13(7, 0.2)
end
log("main1", R(pcall(main1, D[8], D[10], D[6], SD[2])))
log("main1", R(pcall(main1, D[2], D[7], D[7], SD[6])))
log("main1", R(pcall(main1, D[7], D[6], D[8], SD[1])))
for i = 1, #CL do
	log("CL", i, CL[i](i))
end
log("end", ACC, KC, #TBL, CT[1], CT[2], CT[3], CS.s)
print(table.concat(LOG, "\n"))

--== CF_RD_fuzz_r5_1000002
local count = 0
local log = {}
local cfg = {n = 1}
local a = tonumber("3")
local function tick(v)
    count += 1
    return v
end
local function key(k)
    count += 1
    return k
end
local function tail(...)
    return ...
end
local function show(tag, t)
    local keys = {}
    for k, v in pairs(t) do
        local ty = type(v)
        keys[#keys + 1] = tostring(k) .. "=" .. (if ty == "table" or ty == "function" then ty else tostring(v))
    end
    local n = 0
    for _ in ipairs(t) do
        n += 1
    end
    print(tag, #t, rawlen(t), n, tostring((next(t))), table.concat(keys, ","), count)
end
local LOG = {}
local MTN = {__newindex = function(s, k, v)
    LOG[#LOG + 1] = "new." .. tostring(k)
    rawset(s, k, v)
end}
local function set(t, k, v)
    t[k] = v
end
local flag = true
local t, z = {}, 0
for i = 4, 1, -1 do t[i] = i end
for i = 2, 1, -1 do t[i] = i end
if flag then t.d = flag end
t.on, t.e = flag, nil
t[#t + 1] = flag and "w" or "v"
t[#t + 1] = count
show("t", t)
print(table.concat(LOG, " "))

--== CF_RD_fuzz_r5_2000066
local count = 0
local log = {}
local cfg = {n = 1}
local a = tonumber("3")
local function tick(v)
    count += 1
    return v
end
local function key(k)
    count += 1
    return k
end
local function tail(...)
    return ...
end
local function show(tag, t)
    local keys = {}
    for k, v in pairs(t) do
        local ty = type(v)
        keys[#keys + 1] = tostring(k) .. "=" .. (if ty == "table" or ty == "function" then ty else tostring(v))
    end
    local n = 0
    for _ in ipairs(t) do
        n += 1
    end
    print(tag, #t, rawlen(t), n, tostring((next(t))), table.concat(keys, ","), count)
end
local LOG = {}
local MTN = {__newindex = function(s, k, v)
    LOG[#LOG + 1] = "new." .. tostring(k)
    rawset(s, k, v)
end}
local function set(t, k, v)
    t[k] = v
end
local function make(flag, ...)
    local z, t = 0, {}
    if flag then t.pos = 35 end
    for i = 1, 2 do t[i] = i end
    t.x = {}
    t.on, t.off = flag and "w" or "v", flag
    set(t, "x", flag and "w" or "v")
    return t
end
show("t1", make(true, 1, nil, 3))
show("t2", make(false))
print(table.concat(LOG, " "))

--== CF_RD_fuzz_r1_227
local Lg = {}
local function log(...)
	local n = select('#', ...)
	local t = {}
	for i = 1, n do t[i] = tostring((select(i, ...))) end
	Lg[#Lg + 1] = table.concat(t, ' ')
end
local F = {}
local O = {v = 0}
function O:add(x) self.v += x return self end
local function h1(a)
	if a > 5 then return a - 1 end
	return a * 2 + 2
end
local function h2(a)
	if a > 0 then return a - 1 end
	return a * 2 + 3
end
local function m3(a, ...)
	if a % 2 == 0 then return a, nil, ... end
	return a + 1, ...
end
local v4 = -3
v4 += v4
v4 = v4
local g5 = 0
repeat
	g5 += 1
	local u6 = g5 * 3
	if not (h1(g5) < h1(u6)) or g5 == 1 then
		break
	end
	local g7 = 0
	repeat
		g7 += 1
		local u8 = g7 * 3
		F[#F + 1] = function() return u8 end
		u6 = if ((v4 * 5) == g7) == (g7 % 2 == 0) then (select('#', m3(1))) else v4
		local v9 = (select('#', m3(4)))
		O:add((u8 - 3)):add(u6)
		log(O.v)
	until g7 >= 1 or u8 > 9
	u6 = u6
	do
		local v4 = v4 + 1
		log(`s{v4}`)
		F[#F + 1] = function() return v4 end
	end
	log((select('#', m3(u6))))
	if 7 ~= g5 then
		break
	end
until g5 >= 3 or u6 > 9
local v10 = ((v4 >= v4) == (v4 % 2 == 0)) and 3 or v4
local v11, v12 = m3(v10)
v11 = v11 or 0
v12 = v12 or 0
log(select('#', m3((v4 * 4))), m3(v11))
v10 += v4
F[#F + 1] = function() return v10 end
F[#F + 1] = function() v4 += 1 return v4 end
v10 += v11
for i13 = 0, 0, 1 do
	local c18 = i13 * 2
	F[#F + 1] = function() c18 += i13 return c18 end
	do
		local v10 = v10 + 1
		log(`s{v10}`)
		F[#F + 1] = function() return v10 end
	end
	if not (v11 < i13) or 4 == 3 then
		break
	end
	for i14 = 0, 4, 2 do
		local c17 = i14 * 2
		F[#F + 1] = function() c17 += i14 return c17 end
		local v15, v16 = m3((select('#', m3(3))))
		v15 = v15 or 0
		v16 = v16 or 0
		log(select('#', m3(h1(3))), m3(v16))
	end
end
O:add(-1):add(v12)
log(O.v)
local t19 = {v10, (select('#', m3(3))), v10, [4] = v4, [2] = v4, m3(v11)}
t19[5] = h2(v10)
t19[5] = (select('#', m3(v11)))
log(#t19, t19.k1, t19[2])
local function f20(p21)
	for j = 1, 3 do
		local q = p21 + j
		F[#F + 1] = function() return q end
		if q % 4 == 0 then return q, j end
	end
	return p21
end
local v22 = f20(3)
log(f20((v10 + 5)))
for i = 1, #F do
	log('F', i, F[i]())
end
for i = 1, #F do
	log('G', i, F[i]())
end
print(table.concat(Lg, '\n'))
