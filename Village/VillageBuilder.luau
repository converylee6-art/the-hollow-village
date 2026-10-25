--[[
	VillageBuilder.luau  -  Saltmarsh Harbour, The Hollow
	Run ONCE from the Roblox Studio command bar (or paste into a Script and run in Studio).

	Before running:
	  1. Import every FBX from Village/fbx/ into ServerStorage.VillageKit, each as a Model named after its file
	     (Asset Manager > Bulk Import, scale 1). The builder never touches the kit; it clones from it.
	  2. Make sure workspace.VillageMap does not exist (the builder aborts if it does).

	What it does (generated from Village/plan/make_plan.py + layout_placements.py via make_builder.py):
	  1 safety        aborts if the map exists, or if the map region already holds terrain (unless CONFIG.OverwriteTerrain = true)
	  2 terrain       Mud harbour bed with Ground / Rock patches, Slate and Cobblestone quays and lanes, Pavement main street,
	                  four terraces and graded bands of Grass up the hill (all under 12 degrees), a Water channel behind a kerb,
	                  sea cliffs, sea (terrain Water) beyond the sea wall, steep wooded-hill boundary, invisible barriers
	  3 placement     1116 models seated on the ground (raycast, 0.05 into the surface)
	  4 markers       68 invisible anchored parts in VillageMap.Markers, tagged Marker_<Type>
	  5 lighting      every value in CONFIG.Lighting / Atmosphere / Sky / ColorCorrection
	  6 lights        17 dim lights, 4 with shadows, flicker script, a slow sweep for the lighthouse beam
	  7 weather       sea fog (camera-following wisps + 8 low fog banks) and 3 spray emitters, under 300 particles
	  8 sound anchors empty Attachments named Snd_*
	  9 report        printed to the Output window

	Coordinates: X = east, Z = south (plan Z), Y up. Harbour bed Y = 0, quay Y = 8, top terrace Y = 24.5. 1 Blender unit = 1 stud.
	Generated - edit the plan scripts and re-run make_builder.py rather than editing the tables by hand (hand edits work too;
	every number is in CONFIG).
]]

local CONFIG = {
	MapName = "VillageMap",
	KitName = "VillageKit",
	Half = 190,                      -- playable half-size (380 x 380)
	IceY = 0,                            -- unused in this map (engine option)
	OverwriteTerrain = false,            -- true = build terrain even if the region already has some
	SeatDepth = 0.05,                    -- models sit this far into the surface
	SeatWarn = 0.3,                      -- report (and lift terrain) when a footprint is this uneven
	FootingMaterial = Enum.Material.Slate,
	SmallPropSize = 6,                   -- props smaller than this cast no shadow
	FootprintTags = {},                  -- every module sits on flat terrace pads, so each is seated at its own pivot
	RemoveParts = { "RigGround" },       -- render-only parts in the kit
	BoundaryWallOffset = 2,
	BoundaryWallHeight = 160,
	VisibleBudget = 6000,
	MaxShadowLights = 6,
	LightScale = 1.0,                    -- multiply every light (lean darker, never brighter for screenshots)
	MarkerSizes = { Obelisk = Vector3.new(7, 6, 7), Altar = Vector3.new(12, 16, 12), Default = Vector3.new(4, 1, 4) },
	ClearBoxes = { Altar = Vector3.new(12, 16, 12), Obelisk = Vector3.new(7, 6, 7), ExitGate = Vector3.new(22, 20, 22) },
	Lighting = {
		ClockTime = 0,
		Brightness = 0.6,
		ExposureCompensation = -0.3,
		Ambient = Color3.fromRGB(14, 16, 20),
		OutdoorAmbient = Color3.fromRGB(26, 30, 36),
		EnvironmentDiffuseScale = 0.3,
		EnvironmentSpecularScale = 0.5,                 -- wet stone catches a little light
		GlobalShadows = true,
		ShadowSoftness = 0.3,
	},
	Atmosphere = {
		Density = 0.45,
		Offset = 0,
		Color = Color3.fromRGB(64, 72, 80),
		Decay = Color3.fromRGB(38, 44, 52),
		Glare = 0,
		Haze = 2.4,
	},
	Sky = {                                   -- no moon, no stars; the Sky_Cloud dome mesh is the near-black cloud ceiling
		CelestialBodiesShown = false,
		StarCount = 0,
		SunAngularSize = 0,
		MoonAngularSize = 0,
	},
	ColorCorrection = {                       -- slight desaturation, cold blue-green tint, a little extra contrast
		Saturation = -0.2,
		Contrast = 0.15,
		Brightness = -0.03,
		TintColor = Color3.fromRGB(205, 224, 228),
	},
	Weather = {                               -- sea fog: big slow wisps near the camera + the low banks in Layout.Emitters
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = Color3.fromRGB(70, 78, 86),
		Transparency = 0.9,
		FlakeSize = 9,
		CameraVolume = Vector3.new(90, 2, 90),
		CameraHeight = 6,
		CameraRate = 6,
		CameraLifetime = 12,
		FallSpeed = 0.6,
		Wind = Vector3.new(1.4, 0.05, 0.5),
		GustRate = 1,
		GustLifetime = 10,
		GustSpeed = 1.5,
		MaxAlive = 300,
	},
	Bounds = {   -- visible-geometry bounds of each kit asset in Blender coordinates (lo/hi), plus triangles
		Boat_Crabber = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Boat_Dory = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Boat_Skiff = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Bollard = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Decal_PurpleLeak = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Decal_RedVeins = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Gear_BuoyRope = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Gear_PotsBoxes = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Gorse_Grass = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Hall_ClockGable = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Hall_Roof40 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Hall_RoofEnd40 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Hall_Stall = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Harbour_Crane = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Harbour_Slipway = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Harbour_Steps = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lane_BenchBin = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lane_LampPost = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lane_Outhouse = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lane_PhonePost = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lane_WashingPole = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lifeboat = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lighthouse = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Lookout = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Mooring_Chain = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Net_Rack = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Pub_Bar = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Pub_Barrel = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Pub_SettleTable = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Pub_Sign = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Quay_Pier = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Quay_Wall10 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Rock_L = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Rope_Mooring = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Shed_Gable20 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Shed_Roof20 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Shed_Wall10_Door = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Shed_Wall10_Plain = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Sky_Cloud = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Sky_Ring = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Slip_Winch = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Chimney = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Corner = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Gable20 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Porch = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Roof20_Pantile = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Roof20_Slate = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Wall10_Bay = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Wall10_Door = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Wall10_Plain = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Wall10_Vault = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Stone_Wall10_Window = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Trawler_Bow = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Trawler_Mid = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Trawler_Stern = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Tree_Bent = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Wall_Garden10 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Wall_Garden10_Gate = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Wall_Yard10 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Weed_Patch = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
		Wood_Partition10 = { lo = { -5, -5, 0 }, hi = { 5, 5, 10 }, tris = 1000 },
	},
	Terrain = {
		Extent = 260,
		MinY = -16,
		MaxY = 90,
		BaseY = -8,
		BaseTop = Enum.Material.Sand,
		BaseSub = Enum.Material.Rock,
		LandSub = Enum.Material.Ground,
		SteepSlope = 0.75,
		SteepMaterial = Enum.Material.Rock,
		Land = {  },
		Pads = { { Name = "T3_Top", Rect = { -232, -232, 232, -170 }, Height = 24.5, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "B3", Rect = { -232, -170, 232, -140 }, Grade = { 24.5, 19 }, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "T2", Rect = { -232, -140, 232, -90 }, Height = 19, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "B2", Rect = { -232, -90, 232, -60 }, Grade = { 19, 13.5 }, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "T1", Rect = { -232, -60, 232, -10 }, Height = 13.5, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "B1", Rect = { -232, -10, 232, 20 }, Grade = { 13.5, 8 }, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "T0_Quay", Rect = { -232, 20, 232, 82 }, Height = 8, Bank = 0.01, Top = Enum.Material.Slate }, { Name = "WestShelf", Rect = { -232, 82, -92, 150 }, Height = 8, Bank = 0.01, Top = Enum.Material.Cobblestone }, { Name = "EastShelf", Rect = { 68, 82, 232, 160 }, Grade = { 8, 11 }, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "Headland", Rect = { 140, 160, 232, 232 }, Grade = { 11, 16 }, Bank = 0.01, Top = Enum.Material.Grass }, { Name = "HarbourBed", Rect = { -92, 82, 68, 124 }, Height = 0, Bank = 0.01, Top = Enum.Material.Mud }, { Name = "Channel", Rect = { -92, 124, 68, 132 }, Height = -3.5, Bank = 0.01, Top = Enum.Material.Mud }, { Name = "SeaWall", Rect = { -92, 132, 68, 138 }, Height = 8.4, Bank = 0.01, Top = Enum.Material.Slate }, { Name = "StationPad", Rect = { 82, 96, 134, 128 }, Height = 8, Bank = 6, Top = Enum.Material.Concrete }, { Name = "LookoutPad", Rect = { 156, 169, 174, 187 }, Height = 12.25, Bank = 5, Top = Enum.Material.Rock }, { Name = "AltarPad_A15", Rect = { 132, 96, 148, 112 }, Height = 8.85, Bank = 7, Top = Enum.Material.Grass }, { Name = "AltarPad_A16", Rect = { 148, 144, 164, 160 }, Height = 10.69, Bank = 7, Top = Enum.Material.Grass }, { Name = "ObeliskPad_108_140", Rect = { 101, 133, 115, 147 }, Height = 10.23, Bank = 5 }, { Name = "GatePad_G1", Rect = { -20, -191, 2, -169 }, Height = 24.5, Bank = 7, Top = Enum.Material.Cobblestone }, { Name = "GatePad_G2", Rect = { 159, 87, 181, 109 }, Height = 8.62, Bank = 7, Top = Enum.Material.Cobblestone }, { Name = "HatchSpawnPad_-6_120", Rect = { -13, 112.5, 1, 126.5 }, Height = 0, Bank = 5 }, { Name = "HatchSpawnPad_-97_100", Rect = { -104, 93, -90, 107 }, Height = 8, Bank = 5 } },
		Ramps = { { Name = "Slipway", Width = 8, Blend = 1, Top = Enum.Material.Slate, Points = { { -62, 80, 8 }, { -62, 82, 8 }, { -62, 122, 0 }, { -62, 124, 0 } } }, { Name = "StepsA", Width = 6, Blend = 1, Top = Enum.Material.Slate, Points = { { 68, 89, 8 }, { 62, 89, 8 }, { 22, 89, 0 }, { 18, 89, 0 } } }, { Name = "StepsB", Width = 6, Blend = 1, Top = Enum.Material.Slate, Points = { { -85, 80, 8 }, { -85, 84, 8 }, { -85, 124, 0 }, { -85, 126, 0 } } }, {
			Name = "LifeboatRamp",
			Width = 9,
			Blend = 1,
			Top = Enum.Material.Concrete,
			Points = { { 94, 112, 8 }, { 88, 112, 8 }, { 48, 112, 0 }, { 44, 112, 0 } },
		} },
		MaterialPolys = { { Name = "MainStreet", Poly = { { -16, -190 }, { -2, -190 }, { -2, 82 }, { -16, 82 } }, Material = Enum.Material.Pavement }, { Name = "QuayApron", Poly = { { -92, 66 }, { 100, 66 }, { 100, 82 }, { -92, 82 } }, Material = Enum.Material.Slate }, { Name = "QuayLane", Poly = { { -190, 72 }, { -92, 72 }, { -92, 82 }, { -190, 82 } }, Material = Enum.Material.Slate }, { Name = "HallApron", Poly = { { 10, 66 }, { 80, 66 }, { 80, 72 }, { 10, 72 } }, Material = Enum.Material.Slate }, { Name = "Lane-40", Poly = { { -190, -40 }, { 190, -40 }, { 190, -28 }, { -190, -28 } }, Material = Enum.Material.Cobblestone }, { Name = "Lane-120", Poly = { { -190, -120 }, { 190, -120 }, { 190, -108 }, { -190, -108 } }, Material = Enum.Material.Cobblestone }, { Name = "Lane40", Poly = { { -190, 40 }, { 190, 40 }, { 190, 52 }, { -190, 52 } }, Material = Enum.Material.Cobblestone }, { Name = "WestQuayLane", Poly = { { -102, 82 }, { -92, 82 }, { -92, 136 }, { -102, 136 } }, Material = Enum.Material.Cobblestone }, { Name = "ShedLane", Poly = { { -132, 88 }, { -122, 88 }, { -122, 128 }, { -132, 128 } }, Material = Enum.Material.Cobblestone }, { Name = "PubYardFloor", Poly = { { 28, -60 }, { 48, -60 }, { 48, -40 }, { 28, -40 } }, Material = Enum.Material.Cobblestone }, { Name = "HallFloor", Poly = { { 10, 26 }, { 80, 26 }, { 80, 66 }, { 10, 66 } }, Material = Enum.Material.Concrete }, { Name = "Alley1", Poly = { { -56, -170 }, { -46, -170 }, { -46, 82 }, { -56, 82 } }, Material = Enum.Material.Cobblestone }, { Name = "Alley2", Poly = { { 88, -170 }, { 100, -170 }, { 100, 20 }, { 88, 20 } }, Material = Enum.Material.Cobblestone }, { Name = "Alley3", Poly = { { 138, -170 }, { 152, -170 }, { 152, 20 }, { 138, 20 } }, Material = Enum.Material.Cobblestone }, { Name = "BedRocky1", Poly = { { -92, 82 }, { -64, 82 }, { -64, 124 }, { -92, 124 } }, Material = Enum.Material.Ground }, { Name = "BedGround", Poly = { { 18, 100 }, { 46, 100 }, { 46, 124 }, { 18, 124 } }, Material = Enum.Material.Ground }, { Name = "BedRocky2", Poly = { { -30, 116 }, { 6, 116 }, { 6, 124 }, { -30, 124 } }, Material = Enum.Material.Rock }, { Name = "EastQuay", Poly = { { 68, 82 }, { 100, 82 }, { 100, 160 }, { 68, 160 } }, Material = Enum.Material.Cobblestone }, {
			Name = "HeadlandPath",
			Poly = { { 115.309, 102.96 }, { 137.309, 122.96 }, { 142.691, 117.04 }, { 120.691, 97.04 } },
			Material = Enum.Material.Ground,
		}, {
			Name = "HeadlandPath",
			Poly = { { 136.359, 121.655 }, { 146.359, 143.655 }, { 153.641, 140.345 }, { 143.641, 118.345 } },
			Material = Enum.Material.Ground,
		}, {
			Name = "HeadlandPath",
			Poly = { { 146.286, 143.486 }, { 154.286, 163.486 }, { 161.714, 160.514 }, { 153.714, 140.514 } },
			Material = Enum.Material.Ground,
		}, {
			Name = "HeadlandPath",
			Poly = { { 154.335, 163.603 }, { 161.335, 179.603 }, { 168.665, 176.397 }, { 161.665, 160.397 } },
			Material = Enum.Material.Ground,
		}, { Name = "Gorse", Poly = { { 118, 140 }, { 140, 140 }, { 140, 162 }, { 118, 162 } }, Material = Enum.Material.LeafyGrass }, { Name = "GateCobbles", Poly = { { -22, -192 }, { 4, -192 }, { 4, -168 }, { -22, -168 } }, Material = Enum.Material.Cobblestone }, { Name = "SeaWallTop", Poly = { { -92, 132 }, { 68, 132 }, { 68, 138 }, { -92, 138 } }, Material = Enum.Material.Slate } },
		Boundary = { { Side = "N", Height = 64, Ramp = 42, Inset = 0, Top = Enum.Material.Grass }, { Side = "E", Height = 46, Ramp = 42, Inset = 0, Top = Enum.Material.Rock }, { Side = "W", Height = 52, Ramp = 42, Inset = 0, Top = Enum.Material.Rock } },
		Water = { { Name = "Sea", Poly = { { -252, 138 }, { 252, 138 }, { 252, 252 }, { -252, 252 } }, Surface = -3 }, { Name = "ChannelSheet", Poly = { { -92, 124 }, { 68, 124 }, { 68, 132 }, { -92, 132 } }, Surface = -2.2 } },
		Barriers = { { Name = "ChannelBarrier", X = -12, Z = 124, W = 160, D = 1.5, H = 40 } },
		WaterCuts = {  },
		Streaks = {  },
	},
	Layout = {
		Placements = {
			{ a = "Stone_Wall10_Plain", x = 15, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 25, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 35, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 45, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 55, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 65, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 75, z = 26.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 15, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = 25, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 35, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 45, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 55, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Bay", x = 65, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 75, z = 65.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 10.8, z = 31, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = 10.8, z = 41, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 10.8, z = 51, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 10.8, z = 61, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 79.2, z = 31, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 79.2, z = 41, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 79.2, z = 51, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 79.2, z = 61, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 10.85, z = 26.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 79.15, z = 26.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 10.85, z = 65.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 79.15, z = 65.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Hall_RoofEnd40", x = 15, z = 46, r = 180, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_Roof40", x = 25, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_Roof40", x = 35, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_Roof40", x = 45, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_Roof40", x = 55, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_Roof40", x = 65, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_RoofEnd40", x = 75, z = 46, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Hall_ClockGable", x = 35, z = 65.2, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -41, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -31, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -21, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -41, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -31, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -21, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -45.2, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -16.8, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -16.8, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -41, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -31, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -21, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -45.2, z = 30, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -16.8, z = 30, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -16, z = 30, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -81, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -71, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -61, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -81, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -71, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -61, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -85.2, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -85.2, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -56.8, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -56.8, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -81, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -71, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -61, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -85.2, z = 30, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -56.8, z = 30, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -86, z = 30, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Porch", x = -61, z = 40, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -115, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -105, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -115, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -105, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -100.8, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -100.8, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -115, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -105, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -119.2, z = 30, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -100.8, z = 30, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -100, z = 30, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -161, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -151, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -141, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = -161, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -151, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -141, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -165.2, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -165.2, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -161, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -151, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -141, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -165.2, z = 30, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -136.8, z = 30, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -166, z = 30, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 95, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 105, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 115, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 95, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 105, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 115, z = 39.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 90.8, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 90.8, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 119.2, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 119.2, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 90.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 119.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 90.85, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 119.15, z = 39.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 95, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 105, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 115, z = 30, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 90.8, z = 30, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 119.2, z = 30, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 90, z = 30, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 135, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 145, z = 20.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 135, z = 49.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 145, z = 49.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 130.8, z = 25, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 130.8, z = 35, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 130.8, z = 45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 149.2, z = 25, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 149.2, z = 35, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 149.2, z = 45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 130.85, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 149.15, z = 20.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 130.85, z = 49.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 149.15, z = 49.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 140, z = 25, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 140, z = 35, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 140, z = 45, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 140, z = 20.8, r = 180, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 140, z = 49.2, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 140, z = 20, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 105, z = 52.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 115, z = 52.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 105, z = 71.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 115, z = 71.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 100.8, z = 57, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 100.8, z = 67, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 119.2, z = 57, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 119.2, z = 67, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = 52.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 119.15, z = 52.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = 71.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 119.15, z = 71.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 105, z = 62, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 115, z = 62, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 100.8, z = 62, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 119.2, z = 62, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 120, z = 62, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -41, z = 52.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -31, z = 52.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -41, z = 71.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -31, z = 71.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = 57, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = 67, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -26.8, z = 57, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -26.8, z = 67, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = 52.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -26.85, z = 52.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = 71.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -26.85, z = 71.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -41, z = 62, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -31, z = 62, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -45.2, z = 62, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -26.8, z = 62, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -26, z = 62, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -81, z = 52.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -71, z = 52.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -81, z = 71.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -71, z = 71.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -85.5, z = 57, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -85.5, z = 67, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -66.5, z = 57, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -66.5, z = 67, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.382, z = 52.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -66.618, z = 52.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -85.382, z = 71.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -66.618, z = 71.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -81, z = 62, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -71, z = 62, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -85.5, z = 62, r = 270, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -66.5, z = 62, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -115, z = 52.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -105, z = 52.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -115, z = 71.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -105, z = 71.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -119.5, z = 57, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -119.5, z = 67, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -100.5, z = 57, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -100.5, z = 67, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.382, z = 52.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -100.618, z = 52.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -119.382, z = 71.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -100.618, z = 71.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -115, z = 62, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -105, z = 62, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -119.5, z = 62, r = 270, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -100.5, z = 62, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -41, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -31, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -21, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -41, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -31, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -21, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -45.2, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -16.8, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -16.8, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -41, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -31, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -21, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -45.2, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -16.8, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -16, z = -50, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -81, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -71, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -61, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = -81, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -71, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -61, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -85.2, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -85.2, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -56.8, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -56.8, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -81, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -71, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -61, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -85.2, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -56.8, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -86, z = -50, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -115, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -105, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -115, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -105, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -100.8, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -100.8, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -115, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -105, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -119.2, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -100.8, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -100, z = -50, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -161, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -151, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -141, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -161, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -151, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -141, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -165.2, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -165.2, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -161, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -151, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -141, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -165.2, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -136.8, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -166, z = -50, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 3, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 13, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 23, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 3, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = 13, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 23, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -1.2, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -1.2, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 27.2, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 27.2, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -1.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 27.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -1.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 27.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 3, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 13, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 23, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -1.2, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 27.2, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -2, z = -50, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 63, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 73, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 83, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 63, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 73, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 83, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 58.8, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 58.8, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 87.2, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 87.2, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 58.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 87.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 58.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 87.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 63, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 73, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 83, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 58.8, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 87.2, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 88, z = -50, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 105, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 115, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 125, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 135, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 105, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 115, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 125, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 135, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 100.8, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 100.8, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 139.2, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 139.2, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 139.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 139.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 105, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 115, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 125, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 135, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 100.8, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 139.2, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 100, z = -50, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 140, z = -50, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 157, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 167, z = -59.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 157, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 167, z = -40.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 152.8, z = -55, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 152.8, z = -45, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 171.2, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 171.2, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 152.85, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 171.15, z = -59.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 152.85, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 171.15, z = -40.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 157, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 167, z = -50, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 152.8, z = -50, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 171.2, z = -50, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 172, z = -50, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -41, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -31, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -21, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -41, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -31, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -21, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -45.2, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -16.8, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -16.8, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -45.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -16.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -41, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -31, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = -21, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -45.2, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -16.8, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -46, z = -130, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Porch", x = -41, z = -120, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -81, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -71, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -61, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -81, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -71, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -61, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -85.2, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -85.2, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -56.8, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -56.8, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -85.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -56.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -81, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -71, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -61, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -85.2, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -56.8, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -86, z = -130, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -115, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -105, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -115, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -105, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -119.2, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -100.8, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -100.8, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -119.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -100.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -115, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -105, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -119.2, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -100.8, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -100, z = -130, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -161, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -151, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -141, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -161, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = -151, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Vault", x = -141, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -165.2, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -165.2, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -136.8, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -165.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -136.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -161, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -151, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = -141, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -165.2, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -136.8, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = -166, z = -130, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 3, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 13, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 23, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 3, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 13, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 23, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = -1.2, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = -1.2, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 27.2, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 27.2, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -1.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 27.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -1.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 27.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 3, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 13, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 23, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = -1.2, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 27.2, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 28, z = -130, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 53, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 63, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 73, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 83, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 53, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 63, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 73, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 83, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 48.8, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 48.8, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 87.2, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 87.2, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 48.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 87.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 48.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 87.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 53, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 63, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 73, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 83, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 48.8, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 87.2, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 48, z = -130, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 88, z = -130, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 105, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 115, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 125, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 105, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 115, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 125, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 100.8, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 100.8, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 129.2, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 129.2, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 129.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 100.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 129.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 105, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 115, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Pantile", x = 125, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 100.8, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 129.2, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 100, z = -130, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Porch", x = 125, z = -120, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 145, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 155, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 165, z = -139.2, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Door", x = 145, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 155, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 165, z = -120.8, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 140.8, z = -135, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Window", x = 140.8, z = -125, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 169.2, z = -135, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 169.2, z = -125, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 140.85, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 169.15, z = -139.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 140.85, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 169.15, z = -120.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 145, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 155, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 165, z = -130, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 140.8, z = -130, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 169.2, z = -130, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Chimney", x = 170, z = -130, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -117, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -107, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -117, z = 127.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -107, z = 127.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -121.5, z = 93, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -121.5, z = 103, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -121.5, z = 113, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -121.5, z = 123, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -102.5, z = 93, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -102.5, z = 103, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -102.5, z = 113, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -102.5, z = 123, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -121.382, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -102.618, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -121.382, z = 127.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -102.618, z = 127.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -112, z = 93, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -112, z = 103, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -112, z = 113, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -112, z = 123, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -112, z = 88.5, r = 180, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -112, z = 127.5, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -147, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -137, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -147, z = 127.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -137, z = 127.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -151.5, z = 93, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -151.5, z = 103, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -151.5, z = 113, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -151.5, z = 123, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -132.5, z = 93, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -132.5, z = 103, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -132.5, z = 113, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -132.5, z = 123, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -151.382, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -132.618, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -151.382, z = 127.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -132.618, z = 127.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -142, z = 93, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -142, z = 103, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -142, z = 113, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -142, z = 123, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -142, z = 88.5, r = 180, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -142, z = 127.5, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -177, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -167, z = 88.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -177, z = 107.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -167, z = 107.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -181.5, z = 93, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -181.5, z = 103, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -162.5, z = 93, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -162.5, z = 103, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -181.382, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -162.618, z = 88.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -181.382, z = 107.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -162.618, z = 107.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -177, z = 98, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -167, z = 98, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -181.5, z = 98, r = 270, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -162.5, z = 98, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Door", x = -177, z = 118.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -167, z = 118.5, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -177, z = 137.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -167, z = 137.5, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -181.5, z = 123, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -181.5, z = 133, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -162.5, z = 123, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Shed_Wall10_Plain", x = -162.5, z = 133, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = -181.382, z = 118.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -162.618, z = 118.618, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -181.382, z = 137.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Stone_Corner", x = -162.618, z = 137.382, r = 0, m = "ground", y = nil, s = 0.727, t = "Building" },
			{ a = "Shed_Roof20", x = -177, z = 128, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Roof20", x = -167, z = 128, r = 0, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -181.5, z = 128, r = 270, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Shed_Gable20", x = -162.5, z = 128, r = 90, m = "groundoff", y = 16, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 93, z = 102.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 103, z = 102.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 113, z = 102.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 123, z = 102.8, r = 180, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 93, z = 121.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 103, z = 121.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 113, z = 121.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 123, z = 121.2, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Bay", x = 88.8, z = 107, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Bay", x = 88.8, z = 117, r = 270, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 127.2, z = 107, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Wall10_Plain", x = 127.2, z = 117, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 88.85, z = 102.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 127.15, z = 102.85, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 88.85, z = 121.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Corner", x = 127.15, z = 121.15, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 93, z = 112, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 103, z = 112, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 113, z = 112, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Roof20_Slate", x = 123, z = 112, r = 0, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 88.8, z = 112, r = 270, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Stone_Gable20", x = 127.2, z = 112, r = 90, m = "groundoff", y = 22, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 50, z = 31, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 50, z = 41, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 60, z = 31, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 60, z = 41, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 70, z = 31, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 70, z = 41, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = -31, z = 62, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wood_Partition10", x = 18, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Wall_Garden10", x = -87, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -77, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -67, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -57, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -47, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -37, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -27, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -17, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -7, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 3, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 13, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 23, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 33, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 43, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 53, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 63, z = 124, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -131, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -121, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -111, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -101, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -91, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -81, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -71, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -61, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -41, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -31, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -21, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -131, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -121, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -101, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -91, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -81, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -71, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -61, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -41, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -31, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -21, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -136, z = -23, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -96, z = -23, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 53, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 63, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 73, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 83, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 103, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 113, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 123, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 133, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 153, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 163, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 173, z = -28, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 53, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 63, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 73, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 83, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 103, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 113, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 123, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 133, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 153, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 163, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 173, z = -10, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 33, z = -60, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 43, z = -60, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 48, z = -55, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 48, z = -45, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 33, z = -40, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 43, z = -40, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -131, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -121, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -111, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -101, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -91, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -81, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -71, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -61, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -41, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = -31, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = -21, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -131, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -121, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -101, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -91, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -81, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -71, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -61, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -41, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -31, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -21, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -136, z = -103, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 3, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 13, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 23, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 33, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 53, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 63, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 73, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 83, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 103, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 113, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 123, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 143, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10_Gate", x = 153, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 163, z = -108, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 3, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 13, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 23, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 33, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 53, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 63, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 73, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 83, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 103, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 113, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 123, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 143, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 153, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 163, z = -90, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 48, z = -103, r = 90, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 45, z = 74, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 55, z = 74, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -51, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -41, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = -31, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 9, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 19, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Yard10", x = 29, z = -180, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 117, z = 150, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 127, z = 150, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Wall_Garden10", x = 137, z = 150, r = 0, m = "ground", y = nil, s = 1, t = "Fence" },
			{ a = "Quay_Wall10", x = -87, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -77, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -47, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -37, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -27, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -17, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -7, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 3, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 13, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 23, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 33, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 43, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -92, z = 107, r = 90, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -92, z = 117, r = 90, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -92, z = 127, r = 90, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 68, z = 87, r = 270, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 68, z = 97, r = 270, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 68, z = 127, r = 270, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -87, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -77, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -67, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -57, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -47, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -37, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -27, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -17, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = -7, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 3, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 13, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 23, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 33, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 43, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 53, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Wall10", x = 63, z = 131.5, r = 180, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = -92, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = -72, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = -52, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = 48, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = 68, z = 82, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = -92, z = 102, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = 68, z = 102, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = 68, z = 122, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = -92, z = 132, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Quay_Pier", x = 68, z = 132, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Harbour_Slipway", x = -62, z = 102, r = 90, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Harbour_Steps", x = 42, z = 89, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Harbour_Steps", x = -85, z = 104, r = 90, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Harbour_Slipway", x = 68, z = 112, r = 0, m = "abs", y = 0, s = 1, t = "Harbour" },
			{ a = "Trawler_Stern", x = -28, z = 109, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Trawler_Mid", x = -6, z = 109, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Trawler_Bow", x = 15, z = 109, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Boat_Crabber", x = -35, z = 93.75, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Boat_Skiff", x = 8, z = 95, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Boat_Dory", x = -74.5, z = 104, r = 90, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Boat_Skiff", x = 40, z = 116, r = 180, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Hall_Stall", x = 24, z = 48, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Hall_Stall", x = 39, z = 48, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Hall_Stall", x = 24, z = 60, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Hall_Stall", x = 39, z = 60, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Gear_PotsBoxes", x = 74, z = 60, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Gear_PotsBoxes", x = 58, z = 62, r = 90, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Pub_Bar", x = 8, z = -55.2, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Pub_SettleTable", x = 6, z = -47, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Pub_SettleTable", x = 23, z = -52, r = 0, m = "ground", y = nil, s = 1, t = "Furniture" },
			{ a = "Pub_Barrel", x = 45.5, z = -56.5, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Pub_Barrel", x = 31.5, z = -43, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Pub_Sign", x = -1.2, z = -49, r = 270, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lifeboat", x = 108, z = 112, r = 0, m = "ground", y = nil, s = 1, t = "Vehicle" },
			{ a = "Lookout", x = 165, z = 178, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Lighthouse", x = 178, z = 214, r = 0, m = "ground", y = nil, s = 1, t = "Building" },
			{ a = "Lane_Outhouse", x = -130, z = -15, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = -66, z = -15, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = 82, z = -15, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = -130, z = -95, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = -62, z = -95, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = 82, z = -95, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_Outhouse", x = 110, z = -95, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = 72, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = 72, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = 32, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = 32, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = -8, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = -8, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = -48, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = -48, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = -88, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = -88, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = -128, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = -128, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -14.8, z = -168, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_LampPost", x = -3.2, z = -168, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_PhonePost", x = -14.4, z = -36, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_BenchBin", x = -3.6, z = -22, r = 270, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_BenchBin", x = -14.4, z = 40, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_BenchBin", x = -3.6, z = -100, r = 270, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_BenchBin", x = 30, z = 77.5, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = -86, z = -16, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = -24, z = -16, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = 104, z = -16, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = -100, z = -96, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = 20, z = -96, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Lane_WashingPole", x = 66, z = -96, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Harbour_Crane", x = 76, z = 77, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Slip_Winch", x = -77, z = 77, r = 180, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Net_Rack", x = -100, z = 77, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Net_Rack", x = -36, z = 77, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -80, z = 71, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -125, z = 74, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -42, z = 74, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -104, z = 100, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -117, z = 130, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_PotsBoxes", x = -146, z = 130, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_BuoyRope", x = -24, z = 79, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_BuoyRope", x = 50, z = 79, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_BuoyRope", x = -92.5, z = 79, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gear_BuoyRope", x = 96, z = 79, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -88, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -48, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -28, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -8, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = 12, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = 32, z = 80.2, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -90.2, z = 86, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Bollard", x = -90.2, z = 106, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Mooring_Chain", x = -14, z = 87.5, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Mooring_Chain", x = 30, z = 104, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rope_Mooring", x = -27, z = 83, r = 0, m = "abs", y = 0, s = 1, t = "Prop" },
			{ a = "Rope_Mooring", x = 13, z = 83, r = 0, m = "abs", y = 0, s = 1, t = "Prop" },
			{ a = "Mooring_Chain", x = -76, z = 108, r = 90, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Mooring_Chain", x = -4, z = 121.5, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Weed_Patch", x = -84, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -68, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -36, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -20, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -4, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = 12, z = 84, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -46, z = 100, r = 0, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -30, z = 120, r = 53, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = 8, z = 120, r = 106, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = 28, z = 96, r = 159, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = 56, z = 98, r = 212, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = -70, z = 120, r = 265, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Weed_Patch", x = 46, z = 118, r = 318, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Rock_L", x = -50, z = 90, r = 0, m = "ground", y = nil, s = 0.5, t = "Prop" },
			{ a = "Rock_L", x = -10, z = 98, r = 70, m = "ground", y = nil, s = 0.45, t = "Prop" },
			{ a = "Rock_L", x = 22, z = 122, r = 140, m = "ground", y = nil, s = 0.55, t = "Prop" },
			{ a = "Rock_L", x = -66, z = 104, r = 210, m = "ground", y = nil, s = 0.5, t = "Prop" },
			{ a = "Rock_L", x = 58, z = 90, r = 280, m = "ground", y = nil, s = 0.4, t = "Prop" },
			{ a = "Rock_L", x = 146, z = 128, r = 20, m = "ground", y = nil, s = 0.7, t = "Prop" },
			{ a = "Rock_L", x = 146, z = 143, r = 80, m = "ground", y = nil, s = 0.7, t = "Prop" },
			{ a = "Rock_L", x = 174, z = 126, r = 140, m = "ground", y = nil, s = 0.8, t = "Prop" },
			{ a = "Rock_L", x = 126, z = 150, r = 200, m = "ground", y = nil, s = 0.6, t = "Prop" },
			{ a = "Gorse_Grass", x = 122, z = 146, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = 132, z = 156, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = 152, z = 118, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = 166, z = 150, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = 172, z = 160, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = -136, z = 147, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = -112, z = 146, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Gorse_Grass", x = -170, z = 150, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -186, z = 20, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -184, z = 60, r = 47, m = "ground", y = nil, s = 1.1, t = "Prop" },
			{ a = "Rock_L", x = -188, z = 100, r = 94, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -176, z = 146, r = 141, m = "ground", y = nil, s = 0.9, t = "Prop" },
			{ a = "Rock_L", x = -84, z = 148, r = 188, m = "ground", y = nil, s = 0.9, t = "Prop" },
			{ a = "Rock_L", x = 60, z = 150, r = 235, m = "ground", y = nil, s = 0.8, t = "Prop" },
			{ a = "Rock_L", x = 186, z = 40, r = 282, m = "ground", y = nil, s = 1.1, t = "Prop" },
			{ a = "Rock_L", x = 184, z = 80, r = 329, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = 186, z = -40, r = 16, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -186, z = -60, r = 63, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -186, z = -130, r = 110, m = "ground", y = nil, s = 1.1, t = "Prop" },
			{ a = "Rock_L", x = 186, z = -130, r = 157, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Tree_Bent", x = -184, z = -188, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -169.8, z = -188, r = 137, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -155.5, z = -188, r = 274, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -141.3, z = -188, r = 51, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -127.1, z = -188, r = 188, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -112.8, z = -188, r = 325, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -98.6, z = -188, r = 102, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -84.4, z = -188, r = 239, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -70.2, z = -188, r = 16, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -55.9, z = -188, r = 153, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -41.7, z = -188, r = 290, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 15.2, z = -188, r = 67, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 29.5, z = -188, r = 204, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 43.7, z = -188, r = 341, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 57.9, z = -188, r = 118, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 72.2, z = -188, r = 255, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 86.4, z = -188, r = 32, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 100.6, z = -188, r = 169, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 114.8, z = -188, r = 306, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 129.1, z = -188, r = 83, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 143.3, z = -188, r = 220, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 157.5, z = -188, r = 357, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 171.8, z = -188, r = 134, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 186, z = -188, r = 271, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -176, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -159.1, r = 137, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -142.2, r = 274, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -125.2, r = 51, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -108.3, r = 188, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -91.4, r = 325, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -74.5, r = 102, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -57.5, r = 239, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -40.6, r = 16, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -23.7, r = 153, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = -6.8, r = 290, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = 10.2, r = 67, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = 27.1, r = 204, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -188, z = 44, r = 341, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -176, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -159.1, r = 137, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -142.3, r = 274, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -125.4, r = 51, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -108.6, r = 188, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -91.7, r = 325, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -74.9, r = 102, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -58, r = 239, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -41.1, r = 16, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -24.3, r = 153, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -7.4, r = 290, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = 9.4, r = 67, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = 26.3, r = 204, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = 43.1, r = 341, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = 60, r = 118, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Decal_PurpleLeak", x = 22, z = 34, r = 154, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = -47, z = 109, r = 31, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = -76, z = -99, r = 188, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = 36, z = -54, r = 252, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = -118, z = 139, r = 254, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = 108, z = 140, r = 36, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_PurpleLeak", x = 158, z = -19, r = 26, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_RedVeins", x = 36, z = 34, r = 25, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_RedVeins", x = -31, z = -19, r = 25, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_RedVeins", x = -31, z = -99, r = 25, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Decal_RedVeins", x = 156, z = -99, r = 25, m = "ground", y = nil, s = 1, t = "Decal" },
			{ a = "Tree_Bent", x = -228, z = -199, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -212, z = -199, r = 137, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -196, z = -199, r = 274, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -180, z = -199, r = 51, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -164, z = -199, r = 188, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -148, z = -199, r = 325, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -132, z = -199, r = 102, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -116, z = -199, r = 239, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -100, z = -199, r = 16, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -84, z = -199, r = 153, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -68, z = -199, r = 290, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -52, z = -199, r = 67, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -36, z = -199, r = 204, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -20, z = -199, r = 341, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -4, z = -199, r = 118, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 12, z = -199, r = 255, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 28, z = -199, r = 32, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 44, z = -199, r = 169, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 60, z = -199, r = 306, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 76, z = -199, r = 83, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 92, z = -199, r = 220, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 108, z = -199, r = 357, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 124, z = -199, r = 134, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 140, z = -199, r = 271, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 156, z = -199, r = 48, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 172, z = -199, r = 185, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 188, z = -199, r = 322, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 204, z = -199, r = 99, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 220, z = -199, r = 236, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -220, z = -213, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -200, z = -213, r = 137, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -180, z = -213, r = 274, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -160, z = -213, r = 51, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -140, z = -213, r = 188, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -120, z = -213, r = 325, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -100, z = -213, r = 102, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -80, z = -213, r = 239, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -60, z = -213, r = 16, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -40, z = -213, r = 153, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -20, z = -213, r = 290, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 0, z = -213, r = 67, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 20, z = -213, r = 204, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 40, z = -213, r = 341, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 60, z = -213, r = 118, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 80, z = -213, r = 255, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 100, z = -213, r = 32, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 120, z = -213, r = 169, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 140, z = -213, r = 306, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 160, z = -213, r = 83, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 180, z = -213, r = 220, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 200, z = -213, r = 357, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 220, z = -213, r = 134, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -190, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -168, r = 91, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -146, r = 182, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -124, r = 273, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -102, r = 4, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -80, r = 95, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -58, r = 186, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -36, r = 277, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = -14, r = 8, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = 8, r = 99, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = 30, r = 190, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -199, z = 52, r = 281, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -180, r = 40, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -154, r = 131, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -128, r = 222, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -102, r = 313, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -76, r = 44, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -50, r = 135, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = -24, r = 226, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = 2, r = 317, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = 28, r = 48, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = -213, z = 54, r = 139, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -190, r = 0, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -168, r = 91, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -146, r = 182, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -124, r = 273, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -102, r = 4, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -80, r = 95, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -58, r = 186, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -36, r = 277, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = -14, r = 8, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = 8, r = 99, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = 30, r = 190, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 199, z = 52, r = 281, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -180, r = 40, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -154, r = 131, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -128, r = 222, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -102, r = 313, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -76, r = 44, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -50, r = 135, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = -24, r = 226, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = 2, r = 317, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = 28, r = 48, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Tree_Bent", x = 213, z = 54, r = 139, m = "ground", y = nil, s = 1, t = "Tree" },
			{ a = "Rock_L", x = -196, z = 40, r = 0, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -198, z = 110, r = 53, m = "ground", y = nil, s = 1.2, t = "Prop" },
			{ a = "Rock_L", x = -200, z = -40, r = 106, m = "ground", y = nil, s = 1.4, t = "Prop" },
			{ a = "Rock_L", x = -120, z = 154, r = 159, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = -60, z = 156, r = 212, m = "ground", y = nil, s = 1.2, t = "Prop" },
			{ a = "Rock_L", x = 150, z = 192, r = 265, m = "ground", y = nil, s = 1.4, t = "Prop" },
			{ a = "Rock_L", x = 200, z = 120, r = 318, m = "ground", y = nil, s = 1, t = "Prop" },
			{ a = "Rock_L", x = 198, z = 20, r = 11, m = "ground", y = nil, s = 1.2, t = "Prop" },
			{ a = "Sky_Cloud", x = 0, z = 0, r = 0, m = "abs", y = -12, s = 1, t = "Sky" },
			{ a = "Sky_Ring", x = 0, z = 0, r = 0, m = "abs", y = 0, s = 1, t = "Sky" },
		},
		Markers = {
			{ t = "Obelisk", id = "O1", x = 22, z = 34, f = 90, m = "ground", y = nil, n = "O1 market hall sale floor, north-west bay (ceiling 22)", a = {  } },
			{ t = "Obelisk", id = "O2", x = -47, z = 109, f = 90, m = "ground", y = nil, n = "O2 harbour bed, west of the stranded trawler", a = {  } },
			{ t = "Obelisk", id = "O3", x = -76, z = -99, f = 90, m = "ground", y = nil, n = "O3 upper lanes: walled yard on the T2 terrace", a = {  } },
			{ t = "Obelisk", id = "O4", x = 36, z = -54, f = 270, m = "ground", y = nil, n = "O4 the Anchor's back yard of barrels", a = {  } },
			{ t = "Obelisk", id = "O5", x = -118, z = 139, f = 0, m = "ground", y = nil, n = "O5 boat-shed yard, between the sheds and the cliff", a = {  } },
			{ t = "Obelisk", id = "O6", x = 108, z = 140, f = 270, m = "ground", y = nil, n = "O6 lifeboat station, south apron", a = {  } },
			{ t = "Obelisk", id = "O7", x = 158, z = -19, f = 180, m = "ground", y = nil, n = "O7 east lanes: walled yard on the T1 terrace", a = {  } },
			{
				t = "Altar",
				id = "A1",
				x = 36,
				z = 34,
				f = 180,
				m = "ground",
				y = nil,
				n = "A1 market hall sale floor (ceiling 22)",
				a = { Radius = 6, Headroom = 16 },
			},
			{
				t = "Altar",
				id = "A2",
				x = 92,
				z = 74,
				f = 270,
				m = "ground",
				y = nil,
				n = "A2 quay apron east of the market hall",
				a = { Radius = 6, Headroom = 16 },
			},
			{
				t = "Altar",
				id = "A3",
				x = -146,
				z = 66,
				f = 90,
				m = "ground",
				y = nil,
				n = "A3 west quay plaza behind the net lofts",
				a = { Radius = 6, Headroom = 16 },
			},
			{ t = "Altar", id = "A4", x = -116, z = -19, f = 180, m = "ground", y = nil, n = "A4 T1 west yard", a = { Radius = 6, Headroom = 16 } },
			{
				t = "Altar",
				id = "A5",
				x = -31,
				z = -19,
				f = 0,
				m = "ground",
				y = nil,
				n = "A5 T1 yard beside the main street",
				a = { Radius = 6, Headroom = 16 },
			},
			{ t = "Altar", id = "A6", x = 68, z = -19, f = 180, m = "ground", y = nil, n = "A6 T1 east yard", a = { Radius = 6, Headroom = 16 } },
			{
				t = "Altar",
				id = "A7",
				x = -148,
				z = 138,
				f = 90,
				m = "ground",
				y = nil,
				n = "A7 west quay yard south of the boat sheds",
				a = { Radius = 6, Headroom = 16 },
			},
			{ t = "Altar", id = "A8", x = -116, z = -99, f = 180, m = "ground", y = nil, n = "A8 T2 west yard", a = { Radius = 6, Headroom = 16 } },
			{
				t = "Altar",
				id = "A9",
				x = -31,
				z = -99,
				f = 180,
				m = "ground",
				y = nil,
				n = "A9 T2 yard beside the main street",
				a = { Radius = 6, Headroom = 16 },
			},
			{ t = "Altar", id = "A10", x = 18, z = -99, f = 180, m = "ground", y = nil, n = "A10 T2 east yard", a = { Radius = 6, Headroom = 16 } },
			{ t = "Altar", id = "A11", x = 68, z = -99, f = 180, m = "ground", y = nil, n = "A11 T2 east yard 2", a = { Radius = 6, Headroom = 16 } },
			{
				t = "Altar",
				id = "A12",
				x = -70,
				z = -176,
				f = 180,
				m = "ground",
				y = nil,
				n = "A12 top terrace, west of the gate",
				a = { Radius = 6, Headroom = 16 },
			},
			{
				t = "Altar",
				id = "A13",
				x = 46,
				z = -176,
				f = 180,
				m = "ground",
				y = nil,
				n = "A13 top terrace, east of the gate",
				a = { Radius = 6, Headroom = 16 },
			},
			{ t = "Altar", id = "A14", x = 156, z = -99, f = 180, m = "ground", y = nil, n = "A14 T2 far east yard", a = { Radius = 6, Headroom = 16 } },
			{
				t = "Altar",
				id = "A15",
				x = 140,
				z = 104,
				f = 270,
				m = "ground",
				y = nil,
				n = "A15 east shore, below the headland path",
				a = { Radius = 6, Headroom = 16 },
			},
			{
				t = "Altar",
				id = "A16",
				x = 156,
				z = 152,
				f = 0,
				m = "ground",
				y = nil,
				n = "A16 headland, south of the rocks",
				a = { Radius = 6, Headroom = 16 },
			},
			{
				t = "Pallet",
				id = "P1",
				x = 31.5,
				z = 48,
				f = 0,
				m = "ground",
				y = nil,
				n = "P1 market hall: aisle between the stall islands (the one pallet inside)",
				a = { GapWidth = 7 },
			},
			{
				t = "Pallet",
				id = "P2",
				x = 27.2,
				z = -45,
				f = 90,
				m = "ground",
				y = nil,
				n = "P2 the Anchor: back door onto the barrel yard",
				a = { GapWidth = 7 },
			},
			{ t = "Pallet", id = "P3", x = -6, z = 105, f = 0, m = "ground", y = nil, n = "P3 stranded trawler: the hull breach", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P4", x = -117, z = 88.8, f = 180, m = "ground", y = nil, n = "P4 boat shed 1: north door", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P5", x = -137, z = 127.2, f = 0, m = "ground", y = nil, n = "P5 boat shed 2: south door", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P6", x = -41, z = 71.2, f = 0, m = "ground", y = nil, n = "P6 chandlery: shop door onto the quay lane", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P7", x = -81, z = -28, f = 0, m = "ground", y = nil, n = "P7 T1 west yard gateway", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P8", x = 63, z = -28, f = 0, m = "ground", y = nil, n = "P8 T1 east yard gateway", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P9", x = -35, z = 86.5, f = 90, m = "ground", y = nil, n = "P9 beached crabber against the quay wall", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P10", x = 88.8, z = 107, f = 270, m = "ground", y = nil, n = "P10 lifeboat station: north bay door", a = { GapWidth = 8 } },
			{ t = "Pallet", id = "P11", x = -81, z = 71.2, f = 0, m = "ground", y = nil, n = "P11 net loft 1: loft door", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P12", x = 146, z = 135.5, f = 90, m = "ground", y = nil, n = "P12 headland: rock to rock", a = { GapWidth = 7 } },
			{ t = "Pallet", id = "P13", x = -71, z = -120.8, f = 0, m = "ground", y = nil, n = "P13 T2 cottage door on the upper lane", a = { GapWidth = 7 } },
			{ t = "Vault", id = "V1", x = 10.8, z = 41, f = 270, m = "ground", y = nil, n = "V1 market hall west window, the 'god window'", a = { Width = 6 } },
			{ t = "Vault", id = "V2", x = 25, z = 65.2, f = 180, m = "ground", y = nil, n = "V2 market hall quay window", a = { Width = 6 } },
			{ t = "Vault", id = "V3", x = 13, z = -40.8, f = 180, m = "ground", y = nil, n = "V3 the Anchor, bar window onto the lane", a = { Width = 6 } },
			{ t = "Vault", id = "V4", x = 12, z = 109, f = 0, m = "ground", y = nil, n = "V4 trawler hull split over the keelson", a = { Width = 6 } },
			{ t = "Vault", id = "V5", x = 50, z = 74, f = 0, m = "ground", y = nil, n = "V5 low quay wall on the market apron", a = { Width = 6 } },
			{ t = "Vault", id = "V6", x = -81, z = -40.8, f = 180, m = "ground", y = nil, n = "V6 cottage window, T1 west row", a = { Width = 6 } },
			{ t = "Vault", id = "V7", x = -161, z = 39.2, f = 180, m = "ground", y = nil, n = "V7 cottage window, T0 west row", a = { Width = 6 } },
			{ t = "Vault", id = "V8", x = -141, z = -120.8, f = 180, m = "ground", y = nil, n = "V8 cottage window, T2 west row", a = { Width = 6 } },
			{ t = "Vault", id = "V9", x = -71, z = -28, f = 0, m = "ground", y = nil, n = "V9 low yard wall, T1 west lane", a = { Width = 6 } },
			{
				t = "ExitGate",
				id = "G1",
				x = -9,
				z = -180,
				f = 0,
				m = "ground",
				y = nil,
				n = "G1 top of the main street, where the road leaves the village",
				a = { OutDir = { 0, 0, -1 } },
			},
			{ t = "ExitGate", id = "G2", x = 170, z = 98, f = 90, m = "ground", y = nil, n = "G2 headland path, east edge", a = { OutDir = { 1, 0, 0 } } },
			{ t = "HatchSpawn", id = "HA1", x = -9, z = 76, f = 0, m = "ground", y = nil, n = "storm-drain grate at the foot of the main street", a = {  } },
			{ t = "HatchSpawn", id = "HA2", x = 43, z = -46, f = 0, m = "ground", y = nil, n = "cellar trapdoor in the Anchor's yard", a = {  } },
			{ t = "HatchSpawn", id = "HA3", x = -6, z = 119.5, f = 0, m = "ground", y = nil, n = "sluice cover below the trawler breach", a = {  } },
			{ t = "HatchSpawn", id = "HA4", x = 30, z = -114, f = 0, m = "ground", y = nil, n = "storm-drain grate on the upper lane", a = {  } },
			{ t = "HatchSpawn", id = "HA5", x = -97, z = 100, f = 0, m = "ground", y = nil, n = "drain grate on the west quay lane", a = {  } },
			{ t = "Locker", id = "LO1", x = 75, z = 27.5, f = 0, m = "ground", y = nil, n = "market hall cold store, north wall", a = {  } },
			{ t = "Locker", id = "LO2", x = 55, z = 27.5, f = 0, m = "ground", y = nil, n = "market hall auction office, north wall", a = {  } },
			{ t = "Locker", id = "LO3", x = 26.6, z = -56, f = 90, m = "ground", y = nil, n = "the Anchor snug, east wall", a = {  } },
			{ t = "Locker", id = "LO4", x = 100, z = 103.5, f = 0, m = "ground", y = nil, n = "lifeboat station, north wall", a = {  } },
			{ t = "Locker", id = "LO5", x = -41, z = 53.5, f = 0, m = "ground", y = nil, n = "chandlery stock room, north wall", a = {  } },
			{ t = "Locker", id = "LO6", x = 68.5, z = 30, f = 90, m = "ground", y = nil, n = "market hall ice room, east wall", a = {  } },
			{ t = "Chest", id = "CH1", x = 62, z = 64, f = 0, m = "ground", y = nil, n = "market hall loading bay", a = {  } },
			{ t = "Chest", id = "CH2", x = 23, z = -57, f = 0, m = "ground", y = nil, n = "the Anchor snug", a = {  } },
			{ t = "Chest", id = "CH3", x = -112, z = 125, f = 0, m = "ground", y = nil, n = "boat shed 1", a = {  } },
			{ t = "Chest", id = "CH4", x = 122, z = 106, f = 0, m = "ground", y = nil, n = "lifeboat station, beside the boat", a = {  } },
			{ t = "Chest", id = "CH5", x = -26, z = 98, f = 0, m = "ground", y = nil, n = "beside the beached crabber", a = {  } },
			{ t = "KillerSpawn", id = "KI1", x = 8, z = -19, f = 180, m = "ground", y = nil, n = "village green in front of the Anchor (T1 terrace)", a = {  } },
			{ t = "SurvivorSpawn", id = "SU1", x = -170, z = -178, f = 0, m = "ground", y = nil, n = "NW, top terrace by the hill", a = { Count = 4 } },
			{ t = "SurvivorSpawn", id = "SU2", x = 170, z = -178, f = 0, m = "ground", y = nil, n = "NE, top terrace by the hill", a = { Count = 4 } },
			{ t = "SurvivorSpawn", id = "SU3", x = -176, z = 70, f = 0, m = "ground", y = nil, n = "SW, west quay plaza", a = { Count = 4 } },
			{ t = "SurvivorSpawn", id = "SU4", x = 176, z = 168, f = 0, m = "ground", y = nil, n = "SE, headland", a = { Count = 4 } },
		},
		Lights = {
			{ n = "ObeliskLeak", k = "Point", x = 22, y = nil, z = 34, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = -47, y = nil, z = 109, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = -76, y = nil, z = -99, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = 36, y = nil, z = -54, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = -118, y = nil, z = 139, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = 108, y = nil, z = 140, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "ObeliskLeak", k = "Point", x = 158, y = nil, z = -19, c = { 110, 55, 200 }, b = 0.35, r = 10, sh = false, fl = nil, h = 0.5 },
			{ n = "CottageWindow", k = "Point", x = -41, y = nil, z = 36.5, c = { 255, 168, 96 }, b = 0.5, r = 16, sh = true, fl = nil, h = 7.5 },
			{ n = "CottageWindow", k = "Point", x = -31, y = nil, z = -43.5, c = { 255, 168, 96 }, b = 0.5, r = 16, sh = false, fl = nil, h = 7.5 },
			{ n = "CottageWindow", k = "Point", x = 83, y = nil, z = -43.5, c = { 255, 168, 96 }, b = 0.5, r = 16, sh = true, fl = nil, h = 7.5 },
			{ n = "CottageWindow", k = "Point", x = 3, y = nil, z = -123.5, c = { 255, 168, 96 }, b = 0.5, r = 16, sh = false, fl = nil, h = 7.5 },
			{ n = "CottageWindow", k = "Point", x = 95, y = nil, z = 36.5, c = { 255, 168, 96 }, b = 0.5, r = 16, sh = false, fl = "slow", h = 7.5 },
			{ n = "PubSignLamp", k = "Point", x = -3.3, y = nil, z = -49, c = { 255, 176, 100 }, b = 0.7, r = 15, sh = true, fl = "slow", h = 8.8 },
			{ n = "PubBarLamp", k = "Point", x = 8, y = nil, z = -50, c = { 255, 160, 90 }, b = 0.45, r = 15, sh = false, fl = nil, h = 10 },
			{ n = "HarbourLamp", k = "Point", x = -3.2, y = nil, z = 72, c = { 255, 182, 112 }, b = 0.8, r = 24, sh = true, fl = "dying", h = 12.6 },
			{ n = "TopLamp", k = "Point", x = -3.2, y = nil, z = -168, c = { 255, 175, 105 }, b = 0.45, r = 18, sh = false, fl = "dying", h = 12.6 },
			{
				n = "LighthouseBeam",
				k = "Spot",
				x = 178,
				y = nil,
				z = 214,
				c = { 255, 236, 200 },
				b = 1.3,
				r = 280,
				sh = false,
				fl = nil,
				h = 52,
				angle = 16,
				face = { -0.7, -0.05, 0.7 },
				sw = { center = 222, arc = 38, period = 46, tilt = 0.06 },
			},
		},
		Sounds = {
			{ n = "Snd_Waves", x = -70, y = 4, z = 142 },
			{ n = "Snd_Waves", x = 0, y = 4, z = 142 },
			{ n = "Snd_Waves", x = 60, y = 4, z = 142 },
			{ n = "Snd_Waves", x = 120, y = 6, z = 163 },
			{ n = "Snd_Waves", x = -140, y = 6, z = 150 },
			{ n = "Snd_Wind", x = -100, y = 40, z = -170 },
			{ n = "Snd_Wind", x = 0, y = 40, z = -186 },
			{ n = "Snd_Wind", x = 110, y = 40, z = -150 },
			{ n = "Snd_Wind", x = -170, y = 40, z = 20 },
			{ n = "Snd_Wind", x = 170, y = 40, z = 20 },
			{ n = "Snd_Wind", x = 150, y = 22, z = 150 },
			{ n = "Snd_Gulls_Distant", x = -170, y = 26, z = 146 },
			{ n = "Snd_Gulls_Distant", x = 150, y = 30, z = 186 },
			{ n = "Snd_Gulls_Distant", x = 0, y = 30, z = 150 },
			{ n = "Snd_Rigging", x = -6, y = 20, z = 104 },
			{ n = "Snd_Rigging", x = 76, y = 22, z = 77 },
			{ n = "Snd_Rigging", x = -77, y = 8, z = 77 },
			{ n = "Snd_PubSign", x = -3.3, y = nil, z = -49 },
			{ n = "Snd_Lighthouse", x = 178, y = 52, z = 214 },
		},
		Emitters = {
			{
				n = "Fog_Bed1",
				x = -50,
				y = 2,
				z = 100,
				size = { 60, 1, 30 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Bed2",
				x = 20,
				y = 2,
				z = 112,
				size = { 50, 1, 24 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Bed3",
				x = 50,
				y = 2,
				z = 96,
				size = { 30, 1, 20 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Quay1",
				x = -50,
				y = 2,
				z = 76,
				size = { 50, 1, 8 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Quay2",
				x = 50,
				y = 2,
				z = 76,
				size = { 40, 1, 8 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Lane",
				x = -9,
				y = 1.5,
				z = -30,
				size = { 12, 1, 40 },
				r = 0.8,
				lt = 14,
				sp = 1.6,
				sz = 16,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Shed",
				x = -112,
				y = 2,
				z = 134,
				size = { 40, 1, 10 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Fog_Headland",
				x = 140,
				y = 2,
				z = 140,
				size = { 40, 1, 40 },
				r = 1.2,
				lt = 14,
				sp = 1.6,
				sz = 20,
				tr = 0.9,
				col = { 70, 78, 86 },
				acc = Vector3.new(1.2, 0.1, 0.5),
				grow = 1.6,
				spread = 40,
			},
			{
				n = "Spray_Mouth1",
				x = -40,
				y = 6,
				z = 141,
				size = { 14, 1, 4 },
				r = 3,
				lt = 2.4,
				sp = 9,
				sz = 3,
				tr = 0.55,
				col = { 190, 200, 210 },
				acc = Vector3.new(0.6, -2.5, 1.2),
				grow = 2.2,
				spread = 35,
			},
			{
				n = "Spray_Mouth2",
				x = 10,
				y = 6,
				z = 141,
				size = { 14, 1, 4 },
				r = 3,
				lt = 2.4,
				sp = 9,
				sz = 3,
				tr = 0.55,
				col = { 190, 200, 210 },
				acc = Vector3.new(0.6, -2.5, 1.2),
				grow = 2.2,
				spread = 35,
			},
			{
				n = "Spray_Mouth3",
				x = 56,
				y = 6,
				z = 141,
				size = { 14, 1, 4 },
				r = 3,
				lt = 2.4,
				sp = 9,
				sz = 3,
				tr = 0.55,
				col = { 190, 200, 210 },
				acc = Vector3.new(0.6, -2.5, 1.2),
				grow = 2.2,
				spread = 35,
			},
		},
	},
}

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
