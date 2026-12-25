--== V1_reduction_core
local function h14(a, b, c)
	a = a + 1
	if a > 3 then
	end
	return a * b
end
local function main1(a, b)
	local h18 = function(x)
		local s = h14(1e3 - 0xff, x + x, x)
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

--== V2_no_h14
local function main1(a, b)
	local h18 = function(x)
		local s = (1e3 - 0xff) * (x + x)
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

--== V3_local_h18_function
local function main1(a, b)
	local function h18(x)
		local s = x * 3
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

--== V4_no_swap
local function main1(a, b)
	local h18 = function(x)
		local s = x * 3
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
	print(rec23(3), v22)
end
print(pcall(main1, 1, 4))

--== V5_unused_h21
local function main1(a, b)
	local h18 = function(x)
		local s = x * 3
		for i = 1, 1 do
			s = (s + x * i) % 1000
		end
		return s
	end
	local function h21(p, q, r)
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
