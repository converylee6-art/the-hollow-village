--[[
	Appended after the builder in the test run (same chunk, so CONFIG, L, sample, groundY, extentsIn are in scope).
	Checks that the builder ran to the end and that every model's visible geometry sits exactly where the
	plan wants it: footprint centre within 0.05 studs, base within 0.05 studs of the computed seat.
]]
do
	local fails = 0
	local checked = 0
	local idx = 0
	for _, p in ipairs(L.Placements) do
		idx += 1
		local m = CLONES[idx]
		assert(m, "missing clone for placement " .. idx .. " " .. p.a)
		assert(m.Name == p.a, "clone order mismatch at " .. idx .. ": " .. m.Name .. " vs " .. p.a)
		local b = CONFIG.Bounds[p.a]
		local s = p.s or 1
		local rot = CFrame.Angles(0, math.rad(p.r), 0)
		local dmin = Vector3.new(b.lo[1], b.lo[3], -b.hi[2]) * s
		local dmax = Vector3.new(b.hi[1], b.hi[3], -b.lo[2]) * s
		local base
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
			local hi = -math.huge
			for _, q in ipairs(pts) do
				hi = math.max(hi, groundY(q.X, q.Z))
			end
			base = hi - CONFIG.SeatDepth
		end
		local frame = CFrame.new(p.x, base, p.z) * rot
		local amin, amax = extentsIn(m, frame)
		local want = (dmin + dmax) / 2
		local got = (amin + amax) / 2
		local err = math.max(math.abs(want.X - got.X), math.abs(want.Z - got.Z), math.abs(dmin.Y - amin.Y))
		checked += 1
		if err > 0.05 then
			fails += 1
			if fails < 8 then
				print(string.format("PLACEMENT ERROR %s #%d at (%.1f, %.1f): off by %.3f (want %s got %s)", p.a, idx, p.x, p.z, err, tostring(want), tostring(got)))
			end
		end
		-- removed render-only parts
		for _, n in ipairs(CONFIG.RemoveParts) do
			assert(m:FindFirstChild(n, true) == nil, n .. " was not removed from " .. p.a)
		end
		-- collision setup
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored == true, "unanchored part in " .. p.a)
				if string.sub(d.Name, -4) == "_COL" then
					assert(d.Transparency == 1, "visible COL in " .. p.a)
				end
			end
		end
	end
	print(string.format("VERIFY placements: %d checked, %d off by more than 0.05 studs", checked, fails))
	-- markers
	local mk = workspace:FindFirstChild(CONFIG.MapName).Markers
	local n = 0
	for _, f in ipairs(mk:GetChildren()) do
		for _, part in ipairs(f:GetChildren()) do
			n += 1
			assert(part.Transparency == 1 and part.Anchored and not part.CanCollide, "marker not invisible/anchored/non-colliding")
			if part.Name == "Altar" then
				assert(part.Size == Vector3.new(12, 16, 12), "altar marker size")
				assert(part:GetAttribute("Radius") == 6 and part:GetAttribute("Headroom") == 16, "altar attributes")
			end
			if part.Name == "Pallet" then assert(part:GetAttribute("GapWidth"), "pallet GapWidth") end
			if part.Name == "Vault" then assert(part:GetAttribute("Width"), "vault Width") end
			if part.Name == "ExitGate" then assert(typeof(part:GetAttribute("OutDir")) == "Vector3", "gate OutDir") end
		end
	end
	assert(n == #L.Markers, "marker count")
	print(string.format("VERIFY markers: %d, tags %s", n, (function()
		local t = {}
		for k, v in pairs(TAGS) do table.insert(t, k .. "=" .. v) end
		table.sort(t)
		return table.concat(t, " ")
	end)()))
	print(string.format("VERIFY terrain: %d WriteVoxels calls, %d cells, %d filled, %d FillBlock calls", TERRAIN_STATS.writes, TERRAIN_STATS.cells, TERRAIN_STATS.filled, TERRAIN_STATS.fills))
	local mats = {}
	for k, v in pairs(TERRAIN_STATS.mats) do table.insert(mats, k .. "=" .. v) end
	table.sort(mats)
	print("VERIFY terrain materials: " .. table.concat(mats, " "))
	assert(fails == 0, "placement errors")
	print(table.concat(TERRAIN_DUMP, "\n"))
	for i, p in ipairs(L.Placements) do
		local m = CLONES[i]
		local amin, amax = extentsIn(m, CFrame.new(0, 0, 0))
		print(string.format("PLACED %s %.2f %.2f %.2f %.2f %.2f %.2f %s", p.a, amin.X, amin.Z, amax.X, amax.Z, amin.Y, amax.Y, p.t))
	end
end
