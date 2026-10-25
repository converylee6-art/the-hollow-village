--============================================================================================
-- HOLLOW MAP BUILDER ENGINE
-- Generic part of the builder. It reads CONFIG (above) and does, in order:
--   1 safety, 2 terrain, 3 model placement, 4 markers, 5 lighting, 6 lights, 7 weather,
--   8 sound anchors, 9 report.
-- Nothing outside workspace[CONFIG.MapName] is created, moved or deleted, except:
--   * workspace.Terrain inside the map's region (the brief asks for terrain), and only after the
--     region was checked to be empty (or CONFIG.OverwriteTerrain = true);
--   * properties of the Lighting service plus three new children named "<MapName>_Atmosphere",
--     "<MapName>_Sky" and "<MapName>_ColorCorrection" (the brief asks for lighting values).
--============================================================================================

local ServerStorage = game:GetService("ServerStorage")
local Lighting = game:GetService("Lighting")
local CollectionService = game:GetService("CollectionService")

local L = CONFIG.Layout
local T = CONFIG.Terrain
local report = { warnings = {}, lifted = {}, missing = {}, placed = {}, markers = {}, notes = {} }

local function warnf(fmt, ...)
	local msg = string.format(fmt, ...)
	table.insert(report.warnings, msg)
	warn("[" .. CONFIG.MapName .. "] " .. msg)
end

local function note(fmt, ...)
	table.insert(report.notes, string.format(fmt, ...))
end

--------------------------------------------------------------------------------------------
-- 1. SAFETY
--------------------------------------------------------------------------------------------
if workspace:FindFirstChild(CONFIG.MapName) then
	warn("[" .. CONFIG.MapName .. "] workspace." .. CONFIG.MapName .. " already exists. Builder aborted; nothing was changed.")
	return
end

local kit = ServerStorage:FindFirstChild(CONFIG.KitName)
if not kit then
	warnf("ServerStorage.%s not found: terrain, markers, lights and weather will still be built, models will be skipped.", CONFIG.KitName)
end

local terrain = workspace.Terrain
local REGION_MIN = Vector3.new(-T.Extent, T.MinY, -T.Extent)
local REGION_MAX = Vector3.new(T.Extent, T.MaxY, T.Extent)

-- refuse to overwrite existing terrain unless told to
do
	local region = Region3.new(REGION_MIN, REGION_MAX):ExpandToGrid(4)
	local mats, occ = terrain:ReadVoxels(region, 4)
	local size = mats.Size
	local filled = 0
	for x = 1, size.X, 2 do
		for y = 1, size.Y do
			for z = 1, size.Z, 2 do
				if mats[x][y][z] ~= Enum.Material.Air and occ[x][y][z] > 0 then
					filled += 1
				end
			end
		end
	end
	if filled > 0 and not CONFIG.OverwriteTerrain then
		warn(string.format("[%s] The map region already contains terrain (%d sampled cells). Set CONFIG.OverwriteTerrain = true to build over it. Builder aborted; nothing was changed.", CONFIG.MapName, filled))
		return
	end
end

local map = Instance.new("Folder")
map.Name = CONFIG.MapName
local folders = {}
for _, n in ipairs({ "Terrain", "Models", "Markers", "Lights", "Weather", "Sounds", "Boundary" }) do
	local f = Instance.new("Folder")
	f.Name = n
	f.Parent = map
	folders[n] = f
end
map.Parent = workspace

--------------------------------------------------------------------------------------------
-- 2. TERRAIN  (heightfield written with WriteVoxels, then detail passes with FillBlock)
--------------------------------------------------------------------------------------------

-- smoothstep on 0..1
local function smooth(t)
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

local function lerp(a, b, t)
	return a + (b - a) * t
end

-- distance from point (px, pz) to segment a-b, plus the segment parameter t
local function segDist(px, pz, ax, az, bx, bz)
	local dx, dz = bx - ax, bz - az
	local len2 = dx * dx + dz * dz
	local t = 0
	if len2 > 0 then
		t = math.clamp(((px - ax) * dx + (pz - az) * dz) / len2, 0, 1)
	end
	local qx, qz = ax + t * dx, az + t * dz
	return math.sqrt((px - qx) ^ 2 + (pz - qz) ^ 2), t
end

-- distance from a point to the edge of a closed polygon {{x,z},...}
local function polyEdgeDist(px, pz, poly)
	local best = math.huge
	local n = #poly
	for i = 1, n do
		local a, b = poly[i], poly[i % n + 1]
		local d = segDist(px, pz, a[1], a[2], b[1], b[2])
		if d < best then
			best = d
		end
	end
	return best
end

-- even-odd point in polygon
local function inPoly(px, pz, poly)
	local inside = false
	local n = #poly
	for i = 1, n do
		local a, b = poly[i], poly[i % n + 1]
		if (a[2] > pz) ~= (b[2] > pz) then
			local xi = a[1] + (pz - a[2]) * (b[1] - a[1]) / (b[2] - a[2])
			if px < xi then
				inside = not inside
			end
		end
	end
	return inside
end

-- distance from a point to an axis-aligned rect {x0, z0, x1, z1}; 0 inside
local function rectDist(px, pz, r)
	local ex = math.max(r[1] - px, 0, px - r[3])
	local ez = math.max(r[2] - pz, 0, pz - r[4])
	return math.sqrt(ex * ex + ez * ez)
end

-- distance to an open polyline and the height interpolated along it (ramps carry per-vertex heights)
local function rampSample(px, pz, ramp)
	local pts = ramp.Points
	local best, bestH = math.huge, 0
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local d, t = segDist(px, pz, a[1], a[2], b[1], b[2])
		if d < best then
			best = d
			bestH = lerp(a[3], b[3], t)
		end
	end
	return best, bestH
end

-- terrain height and top material at (x, z)
local function sample(x, z)
	local h = T.BaseY
	local top = T.BaseTop
	local land = false
	-- raised land (shore shelves, mounds, hills)
	for _, lp in ipairs(T.Land) do
		if inPoly(x, z, lp.Poly) then
			local d = polyEdgeDist(x, z, lp.Poly)
			local hh = lerp(T.BaseY, lp.Height, smooth(d / lp.Bank))
			if hh > h then
				h = hh
				land = true
				top = lp.Top
			end
		end
	end
	-- pads: flat platforms under buildings and gate pads (lift, never carve buildings into slopes), or graded
	-- terraces whose height runs linearly from Grade[1] at the rect's north edge to Grade[2] at its south edge
	for _, pad in ipairs(T.Pads) do
		local d = rectDist(x, z, pad.Rect)
		local ph = pad.Height
		if pad.Grade then
			local t = math.clamp((z - pad.Rect[2]) / (pad.Rect[4] - pad.Rect[2]), 0, 1)
			ph = lerp(pad.Grade[1], pad.Grade[2], t)
		end
		if d <= 0 then
			h = ph
			land = ph > T.BaseY + 0.5
			top = pad.Top or top
		elseif d < pad.Bank then
			h = lerp(ph, h, smooth(d / pad.Bank))
		end
	end
	-- ramps (plowed road, paths): follow the ramp's own gentle profile inside its corridor
	local onRamp = false
	for _, ramp in ipairs(T.Ramps) do
		local d, rh = rampSample(x, z, ramp)
		if d < ramp.Width then
			h = rh
			onRamp = true
			if ramp.Top then
				top = ramp.Top
			end
		elseif d < ramp.Width + ramp.Blend then
			h = lerp(rh, h, smooth((d - ramp.Width) / ramp.Blend))
		end
	end
	-- material overrides (cracked black ice fields, gravel, mud, ...)
	if not onRamp then
		for _, mp in ipairs(T.MaterialPolys) do
			if inPoly(x, z, mp.Poly) then
				top = mp.Material
			end
		end
	end
	-- boundary: tall unclimbable banks, cliffs or drift walls outside the playable square
	for _, side in ipairs(T.Boundary) do
		local e
		if side.Side == "N" then
			e = -z - CONFIG.Half
		elseif side.Side == "S" then
			e = z - CONFIG.Half
		elseif side.Side == "W" then
			e = -x - CONFIG.Half
		else
			e = x - CONFIG.Half
		end
		if e > -side.Inset then
			local hb = lerp(h, side.Height, smooth((e + side.Inset) / side.Ramp))
			if hb > h then
				h = hb
				top = side.Top
				land = true
			end
		end
	end
	return h, top, land
end

local function buildTerrain()
	local t0 = os.clock()
	local res = 4
	local region = Region3.new(REGION_MIN, REGION_MAX):ExpandToGrid(res)
	local rmin = region.CFrame.Position - region.Size / 2
	local nx = region.Size.X / res
	local ny = region.Size.Y / res
	local nz = region.Size.Z / res
	-- heights and top materials per column
	local H, TOP, LAND = {}, {}, {}
	for i = 1, nx do
		H[i], TOP[i], LAND[i] = {}, {}, {}
		for k = 1, nz do
			local x = rmin.X + (i - 0.5) * res
			local z = rmin.Z + (k - 0.5) * res
			H[i][k], TOP[i][k], LAND[i][k] = sample(x, z)
		end
	end
	-- terrain Water: columns inside a T.Water polygon whose ground is below Surface are filled up to Surface
	local WL = {}
	for i = 1, nx do
		WL[i] = {}
		for k = 1, nz do
			local x = rmin.X + (i - 0.5) * res
			local z = rmin.Z + (k - 0.5) * res
			for _, w in ipairs(T.Water or {}) do
				if H[i][k] < w.Surface - 0.05 and inPoly(x, z, w.Poly) then
					WL[i][k] = math.max(WL[i][k] or -math.huge, w.Surface)
				end
			end
		end
	end
	-- write in slabs of 32 columns along Z to keep memory small
	local slab = 32
	for k0 = 1, nz, slab do
		local k1 = math.min(nz, k0 + slab - 1)
		local mats, occs = {}, {}
		for i = 1, nx do
			mats[i], occs[i] = {}, {}
			for j = 1, ny do
				mats[i][j], occs[i][j] = {}, {}
				local y0 = rmin.Y + (j - 1) * res
				for k = k0, k1 do
					local h = H[i][k]
					-- slope from the neighbours: steep banks show rock
					local hx = H[math.min(i + 1, nx)][k] - H[math.max(i - 1, 1)][k]
					local hz = H[i][math.min(k + 1, nz)] - H[i][math.max(k - 1, 1)]
					local slope = math.sqrt(hx * hx + hz * hz) / (2 * res)
					local occ = math.clamp((h - y0) / res, 0, 1)
					local mat = Enum.Material.Air
					local wl = WL[i][k]
					if occ <= 0 and wl and y0 < wl then
						mat = Enum.Material.Water
						occ = math.clamp((wl - y0) / res, 0, 1)
					elseif occ > 0 then
						if h - y0 <= res then
							mat = TOP[i][k]
							if LAND[i][k] and slope > T.SteepSlope then
								mat = T.SteepMaterial
							end
						else
							mat = LAND[i][k] and T.LandSub or T.BaseSub
						end
					end
					mats[i][j][k - k0 + 1] = mat
					occs[i][j][k - k0 + 1] = occ
				end
			end
		end
		local smin = Vector3.new(rmin.X, rmin.Y, rmin.Z + (k0 - 1) * res)
		local smax = Vector3.new(rmin.X + nx * res, rmin.Y + ny * res, rmin.Z + k1 * res)
		terrain:WriteVoxels(Region3.new(smin, smax), res, mats, occs)
	end
	-- water cut below the surface (leads, ponds, harbour)
	for _, w in ipairs(T.WaterCuts or {}) do
		local cf = CFrame.new(w.X, (w.Top + w.Surface) / 2, w.Z) * CFrame.Angles(0, math.rad(w.Yaw or 0), 0)
		terrain:FillBlock(cf, Vector3.new(w.W, w.Top - w.Surface, w.D), Enum.Material.Air)
		local wcf = CFrame.new(w.X, (w.Surface + w.Bottom) / 2, w.Z) * CFrame.Angles(0, math.rad(w.Yaw or 0), 0)
		terrain:FillBlock(wcf, Vector3.new(w.W, w.Surface - w.Bottom, w.D), Enum.Material.Water)
	end
	-- thin wind-direction streaks / patches on top of the surface
	for _, s in ipairs(T.Streaks or {}) do
		local y = sample(s.X, s.Z)
		local cf = CFrame.new(s.X, y + s.Thick / 2, s.Z) * CFrame.Angles(0, math.rad(s.Yaw), 0)
		terrain:FillBlock(cf, Vector3.new(s.L, s.Thick, s.W), s.Material)
	end
	-- invisible boundary walls (the terrain banks are the visible boundary)
	local half = CONFIG.Half + CONFIG.BoundaryWallOffset
	for _, w in ipairs({ { 0, -half, 2 * half + 4, 4 }, { 0, half, 2 * half + 4, 4 }, { -half, 0, 4, 2 * half + 4 }, { half, 0, 4, 2 * half + 4 } }) do
		local p = Instance.new("Part")
		p.Name = "BoundaryWall"
		p.Anchored = true
		p.CanCollide = true
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = false
		p.Transparency = 1
		p.Size = Vector3.new(w[3], CONFIG.BoundaryWallHeight, w[4])
		p.CFrame = CFrame.new(w[1], T.BaseY + CONFIG.BoundaryWallHeight / 2 - 4, w[2])
		p.Parent = folders.Boundary
	end
	-- invisible barriers (cliff edges, the channel kerb, the sea): centre X, Z, size W x D, height H, optional base Y0 and Yaw
	for _, b in ipairs(T.Barriers or {}) do
		local p = Instance.new("Part")
		p.Name = b.Name or "Barrier"
		p.Anchored = true
		p.CanCollide = true
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = false
		p.Transparency = 1
		p.Size = Vector3.new(b.W, b.H, b.D)
		p.CFrame = CFrame.new(b.X, (b.Y0 or -6) + b.H / 2, b.Z) * CFrame.Angles(0, math.rad(b.Yaw or 0), 0)
		p.Parent = folders.Boundary
	end
	note("terrain written in %.1f s (%d x %d x %d voxels)", os.clock() - t0, nx, ny, nz)
end

buildTerrain()

--------------------------------------------------------------------------------------------
-- 3. MODEL PLACEMENT
--------------------------------------------------------------------------------------------
local terrainParams = RaycastParams.new()
terrainParams.FilterType = Enum.RaycastFilterType.Include
terrainParams.FilterDescendantsInstances = { terrain }

local function groundY(x, z)
	local r = workspace:Raycast(Vector3.new(x, T.MaxY + 50, z), Vector3.new(0, -(T.MaxY - T.MinY + 100), 0), terrainParams)
	if r then
		return r.Position.Y
	end
	local h = sample(x, z)
	return h
end

local function isCol(part)
	return string.sub(part.Name, -4) == "_COL"
end

-- extents of the visible parts of a model, in the space of refCF
local function partsOf(inst)
	local list = inst:GetDescendants()
	if inst:IsA("BasePart") then
		table.insert(list, inst)
	end
	return list
end

local function extentsIn(model, refCF)
	local mn = Vector3.new(math.huge, math.huge, math.huge)
	local mx = -mn
	local any = false
	for _, d in ipairs(partsOf(model)) do
		if d:IsA("BasePart") and not isCol(d) then
			any = true
			local s = d.Size / 2
			for _, c in ipairs({
				Vector3.new(-s.X, -s.Y, -s.Z), Vector3.new(s.X, -s.Y, -s.Z), Vector3.new(-s.X, s.Y, -s.Z), Vector3.new(s.X, s.Y, -s.Z),
				Vector3.new(-s.X, -s.Y, s.Z), Vector3.new(s.X, -s.Y, s.Z), Vector3.new(-s.X, s.Y, s.Z), Vector3.new(s.X, s.Y, s.Z),
			}) do
				local p = refCF:PointToObjectSpace(d.CFrame:PointToWorldSpace(c))
				mn = Vector3.new(math.min(mn.X, p.X), math.min(mn.Y, p.Y), math.min(mn.Z, p.Z))
				mx = Vector3.new(math.max(mx.X, p.X), math.max(mx.Y, p.Y), math.max(mx.Z, p.Z))
			end
		end
	end
	if not any then
		return nil
	end
	return mn, mx
end

local DECOR_TAGS = { Decor = true, Prop = true, Decal = true, Sky = true, Tree = true, Berm = true, Ridge = true, Lead = true, Furniture = true }
local NOCOLLIDE_TAGS = { Decal = true, Sky = true }

local function finishParts(model, tag, smallProp)
	local hasCol = false
	for _, d in ipairs(partsOf(model)) do
		if d:IsA("BasePart") and isCol(d) then
			hasCol = true
		end
	end
	for _, d in ipairs(partsOf(model)) do
		if d:IsA("BasePart") then
			d.Anchored = true
			if isCol(d) then
				d.Transparency = 1
				d.CanCollide = not NOCOLLIDE_TAGS[tag]
				d.CanTouch = false
				d.CanQuery = true
				d.CastShadow = false
			else
				d.CanCollide = (not hasCol) and not DECOR_TAGS[tag]
				d.CanTouch = false
				d.CanQuery = not DECOR_TAGS[tag]
				if smallProp or tag == "Decal" or tag == "Sky" then
					d.CastShadow = false
				end
				if d:IsA("MeshPart") then
					d.CollisionFidelity = Enum.CollisionFidelity.Box
				end
			end
		end
	end
end

local counts = {}

local function placeOne(p)
	if not kit then
		return
	end
	local src = kit:FindFirstChild(p.a)
	if not src then
		report.missing[p.a] = (report.missing[p.a] or 0) + 1
		return
	end
	local b = CONFIG.Bounds[p.a]
	local m = src:Clone()
	for _, n in ipairs(CONFIG.RemoveParts) do
		local c = m:FindFirstChild(n, true)
		while c do
			c:Destroy()
			c = m:FindFirstChild(n, true)
		end
	end
	if m:IsA("Model") and p.s and p.s ~= 1 then
		m:ScaleTo(p.s)
	end
	local s = p.s or 1
	local rot = CFrame.Angles(0, math.rad(p.r), 0)
	-- desired box of the visible geometry in the asset frame (Blender X,Y,Z -> Roblox X,Z,-Y)
	local dmin = Vector3.new(b.lo[1], b.lo[3], -b.hi[2]) * s
	local dmax = Vector3.new(b.hi[1], b.hi[3], -b.lo[2]) * s
	-- base height
	local base
	local lifted = false
	if p.m == "abs" then
		base = p.y
	elseif p.m == "groundoff" then
		base = groundY(p.x, p.z) + p.y
	elseif p.m == "ice" then
		base = (p.y or CONFIG.IceY) - CONFIG.SeatDepth
	else
		local frame = CFrame.new(p.x, 0, p.z) * rot
		local pts = { Vector3.new(p.x, 0, p.z) }
		if CONFIG.FootprintTags[p.t] then
			for _, c in ipairs({ { dmin.X, dmin.Z }, { dmax.X, dmin.Z }, { dmin.X, dmax.Z }, { dmax.X, dmax.Z } }) do
				table.insert(pts, frame:PointToWorldSpace(Vector3.new(c[1], 0, c[2])))
			end
		end
		local hi, lo = -math.huge, math.huge
		for _, q in ipairs(pts) do
			local g = groundY(q.X, q.Z)
			hi = math.max(hi, g)
			lo = math.min(lo, g)
		end
		base = hi - CONFIG.SeatDepth
		if hi - lo > CONFIG.SeatWarn then
			lifted = true
			-- lift, never carve: raise the terrain under the footprint up to the base
			table.insert(report.lifted, string.format("%s at (%.0f, %.0f): corners %.2f studs apart, terrain raised under the footprint", p.a, p.x, p.z, hi - lo))
			local fw, fd = dmax.X - dmin.X, dmax.Z - dmin.Z
			local centre = frame:PointToWorldSpace(Vector3.new((dmin.X + dmax.X) / 2, 0, (dmin.Z + dmax.Z) / 2))
			local hgt = hi - lo + 2
			terrain:FillBlock(CFrame.new(centre.X, hi - hgt / 2, centre.Z) * rot, Vector3.new(fw, hgt, fd), CONFIG.FootingMaterial)
		end
	end
	local frame = CFrame.new(p.x, base, p.z) * rot
	m:PivotTo(frame)
	local amin, amax = extentsIn(m, frame)
	if amin then
		local shift = (dmin + dmax) / 2 - (amin + amax) / 2
		m:PivotTo(m:GetPivot() + frame:VectorToWorldSpace(shift))
	end
	finishParts(m, p.t, math.max(dmax.X - dmin.X, dmax.Z - dmin.Z, dmax.Y - dmin.Y) < CONFIG.SmallPropSize)
	m.Name = p.a
	m:SetAttribute("Asset", p.a)
	m:SetAttribute("Group", p.t)
	local parentFolder = folders.Models:FindFirstChild(p.t)
	if not parentFolder then
		parentFolder = Instance.new("Folder")
		parentFolder.Name = p.t
		parentFolder.Parent = folders.Models
	end
	m.Parent = parentFolder
	counts[p.a] = (counts[p.a] or 0) + 1
	-- seating check (after placement): is the base within SeatWarn of the ground?
	if p.m == "ground" and not lifted then
		local g = groundY(p.x, p.z)
		if math.abs(base - g) > CONFIG.SeatWarn then
			warnf("%s at (%.0f, %.0f) base %.2f vs ground %.2f", p.a, p.x, p.z, base, g)
		end
	end
end

do
	local t0 = os.clock()
	for i, p in ipairs(L.Placements) do
		placeOne(p)
		if i % 100 == 0 then
			task.wait()
		end
	end
	note("placed %d models in %.1f s", #L.Placements, os.clock() - t0)
end

--------------------------------------------------------------------------------------------
-- 4. MARKERS
--------------------------------------------------------------------------------------------
local markerCounts = {}
do
	for _, mk in ipairs(L.Markers) do
		local size = CONFIG.MarkerSizes[mk.t] or CONFIG.MarkerSizes.Default
		local y
		if mk.m == "abs" then
			y = mk.y
		elseif mk.m == "groundoff" then
			y = groundY(mk.x, mk.z) + mk.y
		else
			y = groundY(mk.x, mk.z)
		end
		local f = math.rad(mk.f)
		local fwd = Vector3.new(math.sin(f), 0, -math.cos(f))
		local pos = Vector3.new(mk.x, y + size.Y / 2, mk.z)
		local part = Instance.new("Part")
		part.Name = mk.t
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.CastShadow = false
		part.Transparency = 1
		part.Size = size
		part.CFrame = CFrame.lookAt(pos, pos + fwd)
		part:SetAttribute("Id", mk.id)
		part:SetAttribute("Note", mk.n)
		part:SetAttribute("Facing", mk.f)
		for k, v in pairs(mk.a or {}) do
			if typeof(v) == "table" then
				part:SetAttribute(k, Vector3.new(v[1], v[2], v[3]))
			else
				part:SetAttribute(k, v)
			end
		end
		CollectionService:AddTag(part, "Marker_" .. mk.t)
		local sub = folders.Markers:FindFirstChild(mk.t)
		if not sub then
			sub = Instance.new("Folder")
			sub.Name = mk.t
			sub.Parent = folders.Markers
		end
		part.Parent = sub
		markerCounts[mk.t] = (markerCounts[mk.t] or 0) + 1
	end
end

-- clear-space audit: altars, obelisks and exit-gate pads must be completely clear
local clearProblems = {}
do
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { folders.Models }
	for _, mk in ipairs(L.Markers) do
		local box = CONFIG.ClearBoxes[mk.t]
		if box then
			local part = nil
			for _, c in ipairs(folders.Markers[mk.t]:GetChildren()) do
				if c:GetAttribute("Id") == mk.id then
					part = c
				end
			end
			if part then
				local bottom = part.Position.Y - part.Size.Y / 2
				local cf = CFrame.new(part.Position.X, bottom + 0.3 + box.Y / 2, part.Position.Z) * part.CFrame.Rotation
				local hits = workspace:GetPartBoundsInBox(cf, box - Vector3.new(0, 0.3, 0), params)
				local names = {}
				for _, h in ipairs(hits) do
					local mdl = h:FindFirstAncestorOfClass("Model")
					if mdl and h.Transparency < 1 then
						names[mdl.Name] = true
					end
				end
				local list = {}
				for n in pairs(names) do
					table.insert(list, n)
				end
				if #list > 0 then
					table.insert(clearProblems, string.format("%s %s: %s", mk.t, mk.id, table.concat(list, ", ")))
				end
			end
		end
	end
end

--------------------------------------------------------------------------------------------
-- 5. LIGHTING
--------------------------------------------------------------------------------------------
do
	for k, v in pairs(CONFIG.Lighting) do
		Lighting[k] = v
	end
	local function existing(class)
		for _, c in ipairs(Lighting:GetChildren()) do
			if c:IsA(class) and not string.find(c.Name, CONFIG.MapName, 1, true) then
				return c
			end
		end
	end
	for _, class in ipairs({ "Atmosphere", "Sky" }) do
		local e = existing(class)
		if e then
			warnf("Lighting already has a %s named '%s'. Roblox uses only one; remove it so %s_%s takes effect (not touched by this script).", class, e.Name, CONFIG.MapName, class)
		end
	end
	local atm = Instance.new("Atmosphere")
	atm.Name = CONFIG.MapName .. "_Atmosphere"
	for k, v in pairs(CONFIG.Atmosphere) do
		atm[k] = v
	end
	atm.Parent = Lighting
	local sky = Instance.new("Sky")
	sky.Name = CONFIG.MapName .. "_Sky"
	for k, v in pairs(CONFIG.Sky) do
		sky[k] = v
	end
	sky.Parent = Lighting
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = CONFIG.MapName .. "_ColorCorrection"
	for k, v in pairs(CONFIG.ColorCorrection) do
		cc[k] = v
	end
	cc.Parent = Lighting
end

--------------------------------------------------------------------------------------------
-- 6. LIGHTS
--------------------------------------------------------------------------------------------
local shadowCount = 0
do
	for _, li in ipairs(L.Lights) do
		local y = li.y
		if y == nil then
			y = groundY(li.x, li.z) + (li.h or 2)
		end
		local holder = Instance.new("Part")
		holder.Name = li.n
		holder.Anchored = true
		holder.CanCollide = false
		holder.CanTouch = false
		holder.CanQuery = false
		holder.CastShadow = false
		holder.Transparency = 1
		holder.Size = Vector3.new(0.2, 0.2, 0.2)
		local pos = Vector3.new(li.x, y, li.z)
		if li.face then
			holder.CFrame = CFrame.lookAt(pos, pos + Vector3.new(li.face[1], li.face[2], li.face[3]))
		else
			holder.CFrame = CFrame.new(pos)
		end
		local L2
		if li.k == "Spot" then
			L2 = Instance.new("SpotLight")
			L2.Angle = li.angle or 60
			L2.Face = Enum.NormalId.Front
		else
			L2 = Instance.new("PointLight")
		end
		L2.Color = Color3.fromRGB(li.c[1], li.c[2], li.c[3])
		L2.Brightness = li.b * CONFIG.LightScale
		L2.Range = li.r
		L2.Shadows = li.sh == true
		if L2.Shadows then
			shadowCount += 1
		end
		L2.Parent = holder
		if li.sw then
			-- slow sweep: the holder yaws +-Arc degrees about Center (compass degrees) every Period seconds, tilted down by Tilt (drop per run)
			holder:SetAttribute("SweepCenter", li.sw.center)
			holder:SetAttribute("SweepArc", li.sw.arc)
			holder:SetAttribute("SweepPeriod", li.sw.period)
			holder:SetAttribute("SweepTilt", li.sw.tilt)
			CollectionService:AddTag(holder, CONFIG.MapName .. "_Sweep")
		end
		if li.fl then
			holder:SetAttribute("Flicker", li.fl)
			holder:SetAttribute("BaseBrightness", L2.Brightness)
			CollectionService:AddTag(holder, CONFIG.MapName .. "_Flicker")
		end
		holder.Parent = folders.Lights
	end
	if shadowCount > CONFIG.MaxShadowLights then
		warnf("%d lights cast shadows (brief allows 4-6)", shadowCount)
	end
	-- one server script drives every flickering light (dying headlight, yard light, lamps, fire)
	local s = Instance.new("Script")
	s.Name = "Flicker"
	s.Source = [[
local CS = game:GetService("CollectionService")
local TAG = "]] .. CONFIG.MapName .. [[_Flicker"
local rng = Random.new(7)
local t = 0
while true do
	local dt = task.wait(0.08)
	t += dt
	for _, holder in ipairs(CS:GetTagged(TAG)) do
		local l = holder:FindFirstChildWhichIsA("Light")
		local b = holder:GetAttribute("BaseBrightness") or 1
		local mode = holder:GetAttribute("Flicker")
		if l then
			if mode == "dying" then
				-- mostly on, with short dropouts and stutters
				if rng:NextNumber() < 0.04 then
					l.Brightness = b * rng:NextNumber(0, 0.15)
				elseif rng:NextNumber() < 0.15 then
					l.Brightness = b * rng:NextNumber(0.45, 0.8)
				else
					l.Brightness = b * rng:NextNumber(0.85, 1)
				end
			elseif mode == "fire" then
				l.Brightness = b * (0.75 + 0.25 * math.noise(t * 3, holder.Position.X))
			else
				l.Brightness = b * (0.88 + 0.12 * math.noise(t * 0.7, holder.Position.Z))
			end
		end
	end
end
]]
	s.Parent = folders.Lights
	local sw = Instance.new("Script")
	sw.Name = "Sweep"
	sw.Source = [[
local CS = game:GetService("CollectionService")
local TAG = "]] .. CONFIG.MapName .. [[_Sweep"
local t = 0
while true do
	local dt = task.wait(0.05)
	t += dt
	for _, h in ipairs(CS:GetTagged(TAG)) do
		local f = math.rad(h:GetAttribute("SweepCenter") + h:GetAttribute("SweepArc") * math.sin(t * 2 * math.pi / h:GetAttribute("SweepPeriod")))
		local p = h.Position
		h.CFrame = CFrame.lookAt(p, p + Vector3.new(math.sin(f), -h:GetAttribute("SweepTilt"), -math.cos(f)))
	end
end
]]
	sw.Parent = folders.Lights
end

--------------------------------------------------------------------------------------------
-- 7. WEATHER (camera-following snow + a few gust emitters; particle budget checked)
--------------------------------------------------------------------------------------------
local particleBudget = 0
do
	local W = CONFIG.Weather
	local function emitter(parent, rate, life, speed, size, accel, spread, o)
		o = o or {}
		local e = Instance.new("ParticleEmitter")
		e.Texture = o.tex or W.Texture
		e.Rate = rate
		e.Lifetime = NumberRange.new(life * 0.8, life)
		e.Speed = NumberRange.new(speed * 0.7, speed)
		e.SpreadAngle = Vector2.new(spread, spread)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, size * (o.grow or 0.6)) })
		local tr = o.tr or W.Transparency
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, tr), NumberSequenceKeypoint.new(0.8, tr), NumberSequenceKeypoint.new(1, 1) })
		e.Color = ColorSequence.new(o.col or W.Color)
		e.LightEmission = 0
		e.LightInfluence = 1
		e.Acceleration = accel
		e.Drag = o.drag or 0.6
		e.RotSpeed = NumberRange.new(-(o.rot or 0), o.rot or 0)
		e.EmissionDirection = Enum.NormalId.Bottom
		e.Parent = parent
		particleBudget += rate * life
		return e
	end
	local cam = Instance.new("Part")
	cam.Name = "CameraSnow"
	cam.Anchored = true
	cam.CanCollide = false
	cam.CanTouch = false
	cam.CanQuery = false
	cam.CastShadow = false
	cam.Transparency = 1
	cam.Size = W.CameraVolume
	cam.CFrame = CFrame.new(0, 40, 0)
	emitter(cam, W.CameraRate, W.CameraLifetime, W.FallSpeed, W.FlakeSize, W.Wind, 15)
	cam.Parent = folders.Weather
	local follow = Instance.new("Script")
	follow.Name = "FollowCamera"
	follow.RunContext = Enum.RunContext.Client
	follow.Source = [[
local part = script.Parent:WaitForChild("CameraSnow")
local RunService = game:GetService("RunService")
RunService.RenderStepped:Connect(function()
	local cam = workspace.CurrentCamera
	if cam then
		local p = cam.CFrame.Position
		part.CFrame = CFrame.new(p.X, p.Y + ]] .. tostring(W.CameraHeight) .. [[, p.Z)
	end
end)
]]
	follow.Parent = folders.Weather
	for _, g in ipairs(L.Emitters) do
		local p = Instance.new("Part")
		p.Name = g.n
		p.Anchored = true
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = false
		p.Transparency = 1
		p.Size = Vector3.new(g.size[1], g.size[2], g.size[3])
		local y = groundY(g.x, g.z) + g.y
		p.CFrame = CFrame.new(g.x, y, g.z)
		local e
		if g.r then
			-- per-emitter settings (fog banks, harbour-mouth spray): r rate, lt lifetime, sp speed, sz size, tr transparency, col colour, acc acceleration
			local c = g.col and Color3.fromRGB(g.col[1], g.col[2], g.col[3]) or nil
			e = emitter(p, g.r, g.lt, g.sp, g.sz, g.acc or W.Wind, g.spread or 25, { tr = g.tr, col = c, grow = g.grow, drag = g.drag, rot = g.rot })
		else
			e = emitter(p, W.GustRate, W.GustLifetime, W.GustSpeed, W.FlakeSize * 1.2, W.Wind * 2, 25)
		end
		e.EmissionDirection = Enum.NormalId.Front
		p.CFrame = CFrame.lookAt(p.Position, p.Position + Vector3.new(W.Wind.X, 0, W.Wind.Z))
		p.Parent = folders.Weather
	end
	if particleBudget > W.MaxAlive then
		warnf("particle budget %.0f is over the %d target", particleBudget, W.MaxAlive)
	end
end

--------------------------------------------------------------------------------------------
-- 8. SOUND ANCHORS (empty Attachments; the team adds the audio)
--------------------------------------------------------------------------------------------
do
	local anchor = Instance.new("Part")
	anchor.Name = "SoundAnchors"
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanTouch = false
	anchor.CanQuery = false
	anchor.CastShadow = false
	anchor.Transparency = 1
	anchor.Size = Vector3.new(1, 1, 1)
	anchor.CFrame = CFrame.new(0, 0, 0)
	anchor.Parent = folders.Sounds
	for _, s in ipairs(L.Sounds) do
		local a = Instance.new("Attachment")
		a.Name = s.n
		a.Parent = anchor
		local y = s.y
		if y == nil then
			y = groundY(s.x, s.z) + 3
		end
		a.WorldPosition = Vector3.new(s.x, y, s.z)
	end
end

--------------------------------------------------------------------------------------------
-- 9. REPORT
--------------------------------------------------------------------------------------------
do
	local parts, meshParts, visible, tris = 0, 0, 0, 0
	for _, d in ipairs(map:GetDescendants()) do
		if d:IsA("BasePart") then
			parts += 1
			if d:IsA("MeshPart") then
				meshParts += 1
			end
			if d.Transparency < 1 then
				visible += 1
			end
		end
	end
	for a, n in pairs(counts) do
		local b = CONFIG.Bounds[a]
		if b then
			tris += b.tris * n
		end
	end
	local lines = {}
	local function out(s)
		table.insert(lines, s)
	end
	out("================ " .. CONFIG.MapName .. " build report ================")
	local names = {}
	for a in pairs(counts) do
		table.insert(names, a)
	end
	table.sort(names)
	out("Models placed:")
	for _, a in ipairs(names) do
		out(string.format("  %-28s %d", a, counts[a]))
	end
	out("Markers:")
	local mnames = {}
	for t in pairs(markerCounts) do
		table.insert(mnames, t)
	end
	table.sort(mnames)
	for _, t in ipairs(mnames) do
		out(string.format("  %-14s %d", t, markerCounts[t]))
	end
	if next(report.missing) then
		out("MISSING from ServerStorage." .. CONFIG.KitName .. ":")
		for a, n in pairs(report.missing) do
			out(string.format("  %s (x%d)", a, n))
		end
	end
	out(string.format("Seating: %d models needed terrain lifted under them, %d seating warnings", #report.lifted, #report.warnings))
	for _, s in ipairs(report.lifted) do
		out("  lifted: " .. s)
	end
	for _, s in ipairs(report.warnings) do
		out("  warning: " .. s)
	end
	if #clearProblems > 0 then
		out("CLEAR-SPACE PROBLEMS (altars / obelisks / gate pads):")
		for _, s in ipairs(clearProblems) do
			out("  " .. s)
		end
	else
		out("Clear-space check: every altar, obelisk box and exit-gate pad is clear.")
	end
	out(string.format("Parts: %d (MeshParts %d, visible %d; target under %d visible)", parts, meshParts, visible, CONFIG.VisibleBudget))
	out(string.format("Triangles (estimate from the asset table): %d", tris))
	out(string.format("Shadow-casting lights: %d   Particles alive (estimate): %.0f", shadowCount, particleBudget))
	for _, s in ipairs(report.notes) do
		out("  " .. s)
	end
	print(table.concat(lines, "\n"))
end
