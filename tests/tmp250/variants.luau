--== N_a_local_closure_captures_later_target
local function hk(a, b)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h = function(x)
		local s = hk(1e3 - 0xff, x + x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v = h(b)
	local g = function()
		return b
	end
	print(g(), v)
	b, v = v, b
	return g(), b, v
end
print(pcall(main1, 1, 4))

--== N_a_assign_closure_captures_later_target
local function hk(a, b)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local v, g = 0, nil
	for k = 1, 2 do
		v = hk(b, k) % 50
		g = function()
			return b + k
		end
		b = v
		print(k, g(), v, b)
	end
	return g(), v, b
end
print(pcall(main1, 1, 4))

--== N_a_assign_self_recursive
local function hk(a, b)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local v, f = 0, nil
	for k = 1, 2 do
		v = hk(b, k) % 50
		f = function(n)
			if n <= 0 then
				return 0
			end
			return n + f(n - 1)
		end
		b = v
		print(k, f(k + 1), v, b)
	end
	return f(2), v, b
end
print(pcall(main1, 1, 4))

--== N_b_two_closures
local function hk(a, b)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h = function(x)
		local s = hk(1e3 - 0xff, x + x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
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
print(pcall(main1, 1, 4))

--== N_c_ref_captured_inert
local function hk(a, b)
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
	local h = function(x)
		local s = hk(1e3 - 0xff, x + x)
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local v = h(b)
	c = v
	local function rec(n)
		if n <= 0 then
			return c
		end
		return rec(n - 1) + 1
	end
	print(get(), rec(2))
	c, b = b, c
	return get(), rec(1), b, c
end
print(pcall(main1, 1, 4))
