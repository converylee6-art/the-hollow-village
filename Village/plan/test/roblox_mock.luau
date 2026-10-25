--[[
	Minimal Roblox API mock for running the map builders outside Studio (Luau VM via mlua).
	Covers exactly what hollow_builder_engine.luau uses: Vector3, CFrame, Region3, Enum, Instance trees,
	Models (PivotTo / GetPivot / ScaleTo / Clone), Terrain (ReadVoxels / WriteVoxels / FillBlock), services,
	CollectionService, attributes, and a kit in ServerStorage built from KIT_BOUNDS (generated from bounds.json).
	Kit models are given deliberately odd pivots so the placement maths is tested for pivot independence.
]]

-- ------------------------------------------------------------------ Vector3
local V3 = {}
V3.__index = function(v, k)
	if k == "X" then return rawget(v, 1) end
	if k == "Y" then return rawget(v, 2) end
	if k == "Z" then return rawget(v, 3) end
	if k == "Magnitude" then return math.sqrt(v[1] ^ 2 + v[2] ^ 2 + v[3] ^ 2) end
	if k == "Unit" then
		local m = math.sqrt(v[1] ^ 2 + v[2] ^ 2 + v[3] ^ 2)
		return Vector3.new(v[1] / m, v[2] / m, v[3] / m)
	end
	if k == "Cross" then
		return function(a, b) return Vector3.new(a[2] * b[3] - a[3] * b[2], a[3] * b[1] - a[1] * b[3], a[1] * b[2] - a[2] * b[1]) end
	end
	if k == "Dot" then return function(a, b) return a[1] * b[1] + a[2] * b[2] + a[3] * b[3] end end
	error("Vector3 has no member " .. tostring(k), 2)
end
local function isV(x) return type(x) == "table" and getmetatable(x) == V3 end
V3.__add = function(a, b) assert(isV(a) and isV(b), "Vector3 + non-Vector3") return Vector3.new(a[1] + b[1], a[2] + b[2], a[3] + b[3]) end
V3.__sub = function(a, b) assert(isV(a) and isV(b), "Vector3 - non-Vector3") return Vector3.new(a[1] - b[1], a[2] - b[2], a[3] - b[3]) end
V3.__mul = function(a, b)
	if type(a) == "number" then return Vector3.new(a * b[1], a * b[2], a * b[3]) end
	if type(b) == "number" then return Vector3.new(a[1] * b, a[2] * b, a[3] * b) end
	return Vector3.new(a[1] * b[1], a[2] * b[2], a[3] * b[3])
end
V3.__div = function(a, b)
	if type(b) == "number" then return Vector3.new(a[1] / b, a[2] / b, a[3] / b) end
	return Vector3.new(a[1] / b[1], a[2] / b[2], a[3] / b[3])
end
V3.__unm = function(a) return Vector3.new(-a[1], -a[2], -a[3]) end
V3.__eq = function(a, b) return a[1] == b[1] and a[2] == b[2] and a[3] == b[3] end
V3.__tostring = function(v) return string.format("%.3f, %.3f, %.3f", v[1], v[2], v[3]) end
Vector3 = {
	new = function(x, y, z)
		assert(type(x or 0) == "number" and type(y or 0) == "number" and type(z or 0) == "number", "Vector3.new expects numbers")
		return setmetatable({ x or 0, y or 0, z or 0 }, V3)
	end,
}
Vector3.zero = Vector3.new(0, 0, 0)
Vector2 = { new = function(x, y) return { X = x, Y = y } end }

-- ------------------------------------------------------------------ CFrame (rotation stored as 3x3, columns = right, up, back)
local CF = {}
local function mkCF(p, r) return setmetatable({ p = p, r = r }, CF) end
local function mmul(a, b)
	local c = {}
	for i = 1, 3 do
		c[i] = {}
		for j = 1, 3 do
			c[i][j] = a[i][1] * b[1][j] + a[i][2] * b[2][j] + a[i][3] * b[3][j]
		end
	end
	return c
end
local function mvec(a, v) return Vector3.new(a[1][1] * v[1] + a[1][2] * v[2] + a[1][3] * v[3], a[2][1] * v[1] + a[2][2] * v[2] + a[2][3] * v[3], a[3][1] * v[1] + a[3][2] * v[2] + a[3][3] * v[3]) end
local function mT(a) return { { a[1][1], a[2][1], a[3][1] }, { a[1][2], a[2][2], a[3][2] }, { a[1][3], a[2][3], a[3][3] } } end
local I3 = { { 1, 0, 0 }, { 0, 1, 0 }, { 0, 0, 1 } }
CF.__index = function(cf, k)
	if k == "Position" then return cf.p end
	if k == "X" then return cf.p[1] end
	if k == "Y" then return cf.p[2] end
	if k == "Z" then return cf.p[3] end
	if k == "Rotation" then return mkCF(Vector3.new(0, 0, 0), cf.r) end
	if k == "LookVector" then return -mvec(cf.r, Vector3.new(0, 0, 1)) end
	if k == "PointToWorldSpace" then return function(self, v) return self.p + mvec(self.r, v) end end
	if k == "PointToObjectSpace" then return function(self, v) return mvec(mT(self.r), v - self.p) end end
	if k == "VectorToWorldSpace" then return function(self, v) return mvec(self.r, v) end end
	if k == "VectorToObjectSpace" then return function(self, v) return mvec(mT(self.r), v) end end
	if k == "Inverse" then return function(self) local rt = mT(self.r) return mkCF(-mvec(rt, self.p), rt) end end
	error("CFrame has no member " .. tostring(k), 2)
end
CF.__mul = function(a, b)
	if getmetatable(b) == CF then return mkCF(a.p + mvec(a.r, b.p), mmul(a.r, b.r)) end
	assert(isV(b), "CFrame * expects CFrame or Vector3")
	return a.p + mvec(a.r, b)
end
CF.__add = function(a, v) assert(isV(v), "CFrame + expects Vector3") return mkCF(a.p + v, a.r) end
CF.__sub = function(a, v) return mkCF(a.p - v, a.r) end
local function rx(t) return { { 1, 0, 0 }, { 0, math.cos(t), -math.sin(t) }, { 0, math.sin(t), math.cos(t) } } end
local function ry(t) return { { math.cos(t), 0, math.sin(t) }, { 0, 1, 0 }, { -math.sin(t), 0, math.cos(t) } } end
local function rz(t) return { { math.cos(t), -math.sin(t), 0 }, { math.sin(t), math.cos(t), 0 }, { 0, 0, 1 } } end
CFrame = {
	new = function(x, y, z)
		if isV(x) then return mkCF(x, I3) end
		assert(type(x) == "number" and type(y) == "number" and type(z) == "number", "CFrame.new expects numbers")
		return mkCF(Vector3.new(x, y, z), I3)
	end,
	Angles = function(a, b, c)
		assert(type(a) == "number" and type(b) == "number" and type(c) == "number", "CFrame.Angles expects numbers")
		return mkCF(Vector3.new(0, 0, 0), mmul(mmul(rx(a), ry(b)), rz(c)))
	end,
	lookAt = function(pos, target)
		local look = (target - pos).Unit
		local up = Vector3.new(0, 1, 0)
		if math.abs(look[2]) > 0.999 then up = Vector3.new(0, 0, -1) end
		local right = look:Cross(up).Unit
		local u = right:Cross(look)
		local back = -look
		return mkCF(pos, { { right[1], u[1], back[1] }, { right[2], u[2], back[2] }, { right[3], u[3], back[3] } })
	end,
}
CFrame.identity = CFrame.new(0, 0, 0)

-- ------------------------------------------------------------------ Region3
Region3 = {
	new = function(mn, mx)
		local r = { min = mn, max = mx }
		r.CFrame = CFrame.new((mn + mx) / 2)
		r.Size = mx - mn
		function r:ExpandToGrid(res)
			local function fl(v) return math.floor(v / res) * res end
			local function cl(v) return math.ceil(v / res) * res end
			return Region3.new(Vector3.new(fl(mn.X), fl(mn.Y), fl(mn.Z)), Vector3.new(cl(mx.X), cl(mx.Y), cl(mx.Z)))
		end
		return r
	end,
}

-- ------------------------------------------------------------------ Enum
local enumCache = {}
Enum = setmetatable({}, {
	__index = function(_, typ)
		enumCache[typ] = enumCache[typ] or setmetatable({}, {
			__index = function(t, name)
				local e = setmetatable({ EnumType = typ, Name = name }, { __tostring = function() return "Enum." .. typ .. "." .. name end })
				rawset(t, name, e)
				return e
			end,
		})
		return enumCache[typ]
	end,
})

NumberRange = { new = function(a, b) return { Min = a, Max = b or a } end }
NumberSequenceKeypoint = { new = function(t, v) return { Time = t, Value = v } end }
NumberSequence = { new = function(x) return { Keypoints = x } end }
ColorSequence = { new = function(x) return { c = x } end }
Color3 = { fromRGB = function(r, g, b) return { R = r / 255, G = g / 255, B = b / 255 } end, new = function(r, g, b) return { R = r, G = g, B = b } end }
Random = { new = function() return { NextNumber = function(_, a, b) return (a or 0) + ((b or 1) - (a or 0)) * 0.5 end } end }
task = { wait = function() return 0.03 end }
local realTypeof = typeof
typeof = function(v)
	if isV(v) then return "Vector3" end
	if type(v) == "table" and getmetatable(v) == CF then return "CFrame" end
	return type(v)
end
WARNINGS = {}
warn = function(...)
	local t = table.pack(...)
	local s = {}
	for i = 1, t.n do s[i] = tostring(t[i]) end
	table.insert(WARNINGS, table.concat(s, " "))
	print("WARN: " .. table.concat(s, " "))
end
RaycastParams = { new = function() return {} end }
OverlapParams = { new = function() return {} end }

-- ------------------------------------------------------------------ Instances
local IS_A = {
	Part = { BasePart = true, PVInstance = true }, MeshPart = { BasePart = true, PVInstance = true },
	Model = { PVInstance = true }, PointLight = { Light = true }, SpotLight = { Light = true },
	Script = { LuaSourceContainer = true },
}
local Meta = {}
local state = setmetatable({}, { __mode = "k" })
CLONES = {}

local function newInst(class)
	local o = setmetatable({}, Meta)
	state[o] = { ClassName = class, Name = class, children = {}, attrs = {}, props = {}, parent = nil }
	if class == "Part" or class == "MeshPart" then
		state[o].props.Size = Vector3.new(4, 1, 2)
		state[o].props.CFrame = CFrame.new(0, 0, 0)
		state[o].props.Transparency = 0
	end
	if class == "Model" then state[o].pivot = CFrame.new(0, 0, 0) end
	return o
end

local methods = {}
function methods.GetChildren(self) local t = {} for _, c in ipairs(state[self].children) do table.insert(t, c) end return t end
function methods.GetDescendants(self)
	local t = {}
	local function rec(o) for _, c in ipairs(state[o].children) do table.insert(t, c) rec(c) end end
	rec(self)
	return t
end
function methods.FindFirstChild(self, name, recursive)
	for _, c in ipairs(state[self].children) do
		if state[c].Name == name then return c end
	end
	if recursive then
		for _, c in ipairs(state[self].children) do
			local f = c:FindFirstChild(name, true)
			if f then return f end
		end
	end
	return nil
end
function methods.FindFirstChildWhichIsA(self, class)
	for _, c in ipairs(state[self].children) do if c:IsA(class) then return c end end
end
function methods.FindFirstAncestorOfClass(self, class)
	local p = state[self].parent
	while p do
		if state[p].ClassName == class then return p end
		p = state[p].parent
	end
end
function methods.IsA(self, class)
	local c = state[self].ClassName
	return c == class or (IS_A[c] and IS_A[c][class]) or class == "Instance"
end
function methods.SetAttribute(self, k, v)
	assert(type(k) == "string", "attribute name must be a string")
	local tv = typeof(v)
	assert(tv == "number" or tv == "string" or tv == "boolean" or tv == "Vector3" or v == nil, "bad attribute type for " .. k .. ": " .. tv)
	state[self].attrs[k] = v
end
function methods.GetAttribute(self, k) return state[self].attrs[k] end
function methods.Destroy(self) self.Parent = nil end
function methods.Clone(self)
	local o = newInst(state[self].ClassName)
	local s, d = state[self], state[o]
	d.Name = s.Name
	for k, v in pairs(s.props) do d.props[k] = v end
	for k, v in pairs(s.attrs) do d.attrs[k] = v end
	d.pivot = s.pivot
	for _, c in ipairs(s.children) do c:Clone().Parent = o end
	if s.isKitModel then table.insert(CLONES, o) end
	return o
end
local function baseParts(o)
	local t = {}
	if o:IsA("BasePart") then table.insert(t, o) end
	for _, d in ipairs(o:GetDescendants()) do if d:IsA("BasePart") then table.insert(t, d) end end
	return t
end
function methods.GetPivot(self)
	local s = state[self]
	if s.ClassName == "Model" then return s.pivot end
	return s.props.CFrame
end
function methods.PivotTo(self, cf)
	assert(getmetatable(cf) == CF, "PivotTo expects a CFrame")
	local old = self:GetPivot()
	local delta = cf * old:Inverse()
	for _, p in ipairs(baseParts(self)) do
		state[p].props.CFrame = delta * state[p].props.CFrame
	end
	if state[self].ClassName == "Model" then state[self].pivot = cf end
end
function methods.ScaleTo(self, s)
	assert(type(s) == "number" and s > 0, "ScaleTo expects a positive number")
	local piv = self:GetPivot()
	for _, p in ipairs(baseParts(self)) do
		local cf = state[p].props.CFrame
		local rel = piv:PointToObjectSpace(cf.Position) * s
		state[p].props.CFrame = mkCF(piv:PointToWorldSpace(rel), cf.r)
		state[p].props.Size = state[p].props.Size * s
	end
end
function methods.GetService(self, name) return SERVICES[name] or error("no service " .. name) end
-- terrain
function methods.ReadVoxels(self, region, res)
	assert(res == 4, "resolution must be 4")
	local n = region.Size / res
	local mats, occ = { Size = n }, { Size = n }
	for x = 1, n.X do
		mats[x], occ[x] = {}, {}
		for y = 1, n.Y do
			mats[x][y], occ[x][y] = {}, {}
			for z = 1, n.Z do
				mats[x][y][z] = Enum.Material.Air
				occ[x][y][z] = 0
			end
		end
	end
	return mats, occ
end
TERRAIN_STATS = { writes = 0, cells = 0, filled = 0, fills = 0, mats = {} }
function methods.WriteVoxels(self, region, res, mats, occ)
	assert(res == 4, "resolution must be 4")
	local n = region.Size / res
	assert(math.abs(n.X - math.floor(n.X)) < 1e-6 and math.abs(n.Y - math.floor(n.Y)) < 1e-6 and math.abs(n.Z - math.floor(n.Z)) < 1e-6, "region not on grid")
	assert(#mats == n.X and #occ == n.X, "voxel X size mismatch")
	for x = 1, n.X do
		assert(#mats[x] == n.Y, "voxel Y size mismatch")
		for y = 1, n.Y do
			assert(#mats[x][y] == n.Z and #occ[x][y] == n.Z, "voxel Z size mismatch " .. #mats[x][y] .. " vs " .. n.Z)
			for z = 1, n.Z do
				local m, o = mats[x][y][z], occ[x][y][z]
				assert(type(m) == "table" and m.EnumType == "Material", "bad material")
				assert(type(o) == "number" and o >= 0 and o <= 1, "bad occupancy")
				TERRAIN_STATS.cells += 1
				if o > 0 then
					TERRAIN_STATS.filled += 1
					TERRAIN_STATS.mats[m.Name] = (TERRAIN_STATS.mats[m.Name] or 0) + 1
				end
			end
		end
	end
	TERRAIN_STATS.writes += 1
	-- surface dump for the preview image: highest filled cell per column
	local rmin = region.min
	for x = 1, n.X do
		for z = 1, n.Z do
			for y = n.Y, 1, -1 do
				local o = occ[x][y][z]
				if o > 0 then
					local wx = rmin.X + (x - 0.5) * res
					local wz = rmin.Z + (z - 0.5) * res
					local h = rmin.Y + (y - 1) * res + o * res
					table.insert(TERRAIN_DUMP, string.format("TERR %.0f %.0f %.2f %s", wx, wz, h, mats[x][y][z].Name))
					break
				end
			end
		end
	end
end
TERRAIN_DUMP = {}
function methods.FillBlock(self, cf, size, mat)
	assert(getmetatable(cf) == CF and isV(size) and type(mat) == "table" and mat.EnumType == "Material", "bad FillBlock args")
	assert(size.X > 0 and size.Y > 0 and size.Z > 0, "FillBlock size must be positive: " .. tostring(size))
	TERRAIN_STATS.fills += 1
end
function methods.Raycast() return nil end
function methods.GetPartBoundsInBox(self, cf, size, params)
	assert(getmetatable(cf) == CF and isV(size), "bad GetPartBoundsInBox args")
	return {}
end
function methods.AddTag(self, inst, tag) TAGS[tag] = (TAGS[tag] or 0) + 1 end
function methods.GetTagged() return {} end
TAGS = {}

Meta.__index = function(o, k)
	local s = state[o]
	if k == "Name" then return s.Name end
	if k == "Parent" then return s.parent end
	if k == "ClassName" then return s.ClassName end
	if k == "Position" and s.props.CFrame then return s.props.CFrame.Position end
	if methods[k] then return methods[k] end
	if s.props[k] ~= nil then return s.props[k] end
	local c = o:FindFirstChild(k)
	if c then return c end
	if s.ClassName == "Lighting" or s.ClassName == "Folder" then return nil end
	return nil
end
Meta.__newindex = function(o, k, v)
	local s = state[o]
	if k == "Parent" then
		if s.parent then
			local sib = state[s.parent].children
			for i, c in ipairs(sib) do if c == o then table.remove(sib, i) break end end
		end
		s.parent = v
		if v then table.insert(state[v].children, o) end
		return
	end
	if k == "Name" then assert(type(v) == "string", "Name must be a string") s.Name = v return end
	if k == "Position" then s.props.CFrame = mkCF(v, s.props.CFrame.r) return end
	if k == "WorldPosition" then assert(isV(v), "WorldPosition expects Vector3") end
	if (k == "Size" or k == "CFrame") and (s.ClassName == "Part" or s.ClassName == "MeshPart") then
		if not ((k == "Size" and isV(v)) or (k == "CFrame" and getmetatable(v) == CF)) then
			error(debug.traceback("bad " .. k .. " (" .. typeof(v) .. ")", 2))
		end
	end
	s.props[k] = v
end
Meta.__tostring = function(o) return state[o].Name end

Instance = { new = function(class) return newInst(class) end }

-- services and the kit
SERVICES = {}
for _, n in ipairs({ "ServerStorage", "Lighting", "CollectionService", "RunService" }) do
	local s = newInst(n)
	state[s].Name = n
	SERVICES[n] = s
end
workspace = newInst("Workspace")
state[workspace].Name = "Workspace"
local terr = newInst("Terrain")
state[terr].Name = "Terrain"
terr.Parent = workspace
game = newInst("DataModel")

function BUILD_KIT(kitName, bounds, oddPivots)
	local kit = newInst("Folder")
	kit.Name = kitName
	kit.Parent = SERVICES.ServerStorage
	local k = 0
	for name, b in pairs(bounds) do
		k += 1
		local m = newInst("Model")
		m.Name = name
		state[m].isKitModel = true
		-- visible geometry: two parts that together span the asset bounds (Blender X,Y,Z -> Roblox X,Z,-Y)
		local mn = Vector3.new(b.lo[1], b.lo[3], -b.hi[2])
		local mx = Vector3.new(b.hi[1], b.hi[3], -b.lo[2])
		local mid = (mn + mx) / 2
		local size = mx - mn
		local p1 = newInst("MeshPart")
		p1.Name = "Body"
		p1.Size = Vector3.new(size.X, size.Y * 0.6, size.Z)
		p1.CFrame = CFrame.new(mid.X, mn.Y + size.Y * 0.3, mid.Z)
		p1.Parent = m
		local p2 = newInst("MeshPart")
		p2.Name = "Snow"
		p2.Size = Vector3.new(size.X * 0.5, size.Y * 0.4, size.Z * 0.5)
		p2.CFrame = CFrame.new(mid.X, mn.Y + size.Y * 0.8, mid.Z)
		p2.Parent = m
		-- a collision proxy that pokes out (must be ignored by the bounds maths)
		local col = newInst("MeshPart")
		col.Name = name .. "_COL"
		col.Size = size + Vector3.new(6, 6, 6)
		col.CFrame = CFrame.new(mid.X + 3, mid.Y, mid.Z)
		col.Parent = m
		if name:find("Lead") then
			local w = newInst("MeshPart") w.Name = "Water" w.Parent = m
			local sk = newInst("MeshPart") sk.Name = "IceSheet_skirt" sk.Size = Vector3.new(80, 1, 80) sk.Parent = m
		end
		-- importer pivot: deliberately not the base centre, and rotated, so the builder must not rely on it
		if oddPivots then
			state[m].pivot = CFrame.new(mid.X + 1.7 * (k % 3), mn.Y + 2.3, mid.Z - 0.9)
		end
		m.Parent = kit
	end
	return kit
end

INST_STATE = state
