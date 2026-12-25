--== W_min_self_recursive
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local function rec23(n)
		if not (n > 0) then
			return 0
		end
		return n + rec23(n - 1)
	end
	print(rec23(1), rec23(3))
	b, v22 = v22, b
end
print(pcall(main1, 1, 4))

--== W_b_two_closures
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local function fact(n)
		if n <= 1 then
			return 1
		end
		return n * fact(n - 1)
	end
	local function twice(n)
		return fact(n) * 2
	end
	print(fact(4), twice(3))
	b, v22 = v22, b
	return b, v22
end
print(pcall(main1, 1, 4))

--== W_b_two_self_recursive
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local function even(n)
		if n == 0 then
			return true
		end
		return not even(n - 1)
	end
	local function sum(n)
		if n <= 0 then
			return 0
		end
		return n + sum(n - 1)
	end
	print(even(3), sum(4))
	b, v22 = v22, b
	return b, v22
end
print(pcall(main1, 1, 4))

--== W_a_closure_captures_other_local
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local g = function()
		return b
	end
	print(g())
	b, v22 = v22, b
	return g(), b, v22
end
print(pcall(main1, 1, 4))

--== W_a_closure_captures_param_reassigned
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local g = function()
		return a
	end
	a = 7
	print(g())
	b, v22 = v22, b
	return g(), a, b, v22
end
print(pcall(main1, 1, 4))

--== W_assign_form_self_recursive
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22, rec = 0, nil
	for k = 1, 2 do
		v22 = h18(b + k)
		rec = function(n)
			if not (n > 0) then
				return 0
			end
			return n + rec(n - 1)
		end
		print(k, rec(k + 1))
		b, v22 = v22, b
	end
	return rec(2), b, v22
end
print(pcall(main1, 1, 4))

--== W_c_ref_captured_inert
local function hk(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local c = b
	local get = function()
		return c
	end
	local h18 = function(x)
		local s = hk(1e3 - 0xff, x + x, x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v22 = h18(b)
	local function rec23(n)
		if not (n > 0) then
			return c
		end
		return rec23(n - 1) + 1
	end
	print(get(), rec23(2))
	c = 5
	b, v22 = v22, b
	return get(), rec23(1), b, v22, c
end
print(pcall(main1, 1, 4))
