--== R250_fuzz_r3b_111891_reduced_self_recursive_local
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- fuzz_r3b seed 111891 (same-level sweep on 05f600b), reduced 234 -> 90 lines; failed normal / roblox O2g0, O2g1.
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
		end
		return string.format("%.17g", v)
	elseif t == "string" then
		return "'" .. esc(v) .. "'"
	elseif t == "boolean" or t == "nil" then
		return tostring(v)
	end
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
end
local function E(e)
	if type(e) == "table" then
	end
	return (string.gsub(tostring(e), "^[^\n]-:%d+: ", ""))
end
local function R(ok, ...)
	if ok then
	end
	return ok, E((...))
end
local D = {3, -2, 0.5, 7, 0, 10, -7, 2, 1, 4}
local SD = {"abc", "Hello", "", "x y", "a\0b", "end"}
local function K(k)
end
local function V(n)
end
local function N(x)
	if type(x) == "table" then
	end
end
local CL = {}
local function BUMP(d)
end
local function h6(h6_a)
	if #TBL > 3 then
	end
end
local function h14(h14_a, h14_b, h14_c)
	h14_a = h14_a + 1
	if h14_a > 3 then
	end
	return h14_a * h14_b
end
local function h15(h15_a, h15_b)
end
local function main1(a, b, c, s)
	local h18 = function(h18_a)
		local s19 = h14((1e3 - 0xff), (h18_a + h18_a), h18_a)
		for i20 = 1, 1 do
			s19 = (s19 + h18_a * i20) % 1000
		end
		return s19
	end
	local function h21(h21_a, h21_b, h21_c)
	end
	local v22 = h18(b)
	local function rec23(n)
		if not (n > 0) then
			return 0
		end
		return n + rec23(n - 1)
	end
	log(rec23(1 % 6), rec23(3))
	b, v22 = v22, b
end
log("main1", R(pcall(main1, D[9], D[10], D[2], SD[3])))
for i = 1, #CL do
end
print(table.concat(LOG, "\n"))

--== R250_min_self_recursive_after_inlined_temp
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- Minimal: an inlined helper's result held in a temporary, then the recursive local, then the temporary moved
-- into its local.
local function h(a)
	local s = a * 2
	for i = 1, 1 do
		s = (s + a * i) % 1000
	end
	return s
end
local function main(b)
	local v = h(b)
	local function rec(n)
		if not (n > 0) then
			return 0
		end
		return n + rec(n - 1)
	end
	print(rec(3), v)
	b, v = v, b
	return b, v
end
print(main(4))

--== R250_assign_form_self_recursive
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- Assignment form: existing locals reassigned around a recursive function stored into an existing local.
local function h(a)
	local s = a + 1
	for i = 1, 1 do
		s = (s * 3 + i) % 97
	end
	return s
end
local function main(b)
	local v, f = 0, nil
	for k = 1, 2 do
		v = h(b + k)
		f = function(n)
			if n <= 0 then
				return 0
			end
			return n + f(n - 1)
		end
		b = v
		print(k, f(k + 1), v, b)
	end
	return f(2), v
end
print(main(1))

--== R250_closure_captures_later_target
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- Neighbour (a): a closure capturing another local that the same window assigns later (through a temporary
-- and MOVE). Not a self-capture: the capture is of the register, which both forms write after the closure exists.
local function h(a)
	local s = a * 5
	for i = 1, 1 do
		s = (s + i) % 50
	end
	return s
end
local function main(b)
	local v = h(b)
	local w = 1
	local g = function()
		return w
	end
	w = v
	print(g(), w, v)
	local x = h(b + 1)
	local y
	y = function()
		return x
	end
	x, b = b, x
	return g(), y(), x, b
end
print(main(3))

--== R250_two_closures_one_window
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- Neighbour (b): two local functions (one recursive, one calling the first) between a temporary and its MOVE.
local function h(a)
	local s = a + 7
	for i = 1, 1 do
		s = (s * 2 + i) % 89
	end
	return s
end
local function main(b)
	local v = h(b)
	local function fact(n)
		if n <= 1 then
			return 1
		end
		return n * fact(n - 1)
	end
	local function twice(n)
		return fact(n) * 2
	end
	print(fact(4), twice(3), v)
	b, v = v, b
	return b, v
end
print(main(5))

--== R250_ref_captured_inert_values
-- #250: joinMultiAssign (driver.luau) joined a temporary, a self-capturing local function and the temporary's MOVE
-- into one multiple assignment. `local function f` compiles to NEWCLOSURE R + CAPTURE R: the closure is stored in R
-- before its captures run, so its upvalue is the closure itself. A multiple assignment evaluates every value before
-- assigning any target, so the joined form `local a, f = x, function(n) .. f(n - 1) end` made the self-call read R's
-- previous value (a number at O2g0 / O2g1: "attempt to call a number value"). Fixed by capturesOwnRegister.
-- Neighbour (c): a local captured by reference (refCaptured) and reassigned with inert values in a window,
-- next to a recursive local function.
local function h(a)
	local s = a + 2
	for i = 1, 1 do
		s = (s * 5 + i) % 71
	end
	return s
end
local function main(b)
	local c = b
	local get = function()
		return c
	end
	c = h(b)
	local function rec(n)
		if n <= 0 then
			return c
		end
		return rec(n - 1) + 1
	end
	local t = c
	c = b
	b = t
	return get(), rec(2), b, c
end
print(main(6))
