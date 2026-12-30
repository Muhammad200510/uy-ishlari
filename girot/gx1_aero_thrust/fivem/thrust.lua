-- G'IROT GX1 Aero-Thrust: sovuq gazli reaktiv itarish, vakuum downforce, vertikal sakrash
-- LEFT SHIFT = reaktiv itarish   |   H (o'zgartirsa bo'ladi) = vertikal soplolar
local MODEL   = `gx1aero`
local ACCEL   = 25.3     -- m/s^2 (0-100 km/soat = 1.10 s)
local VMAX    = 430 / 3.6  -- boost chegarasi, m/s
local CAP     = 6.0      -- COPV zaxirasi, soniya
local RECHARGE = 0.45   -- soniyada tiklanadigan zaxira
local DOWN_G  = 2.1      -- 300 km/soatdagi qo'shimcha yopishish (g)
local BONES   = { 'exhaust', 'exhaust_2', 'exhaust_3', 'exhaust_4' }
local gas, fx, lift = CAP, {}, false

local function stopFx()
  for _, h in ipairs(fx) do StopParticleFxLooped(h, false) end
  fx = {}
end

local function startFx(veh)
  if #fx > 0 then return end
  RequestNamedPtfxAsset('veh_xs_vehicle_mods')
  if not HasNamedPtfxAssetLoaded('veh_xs_vehicle_mods') then return end
  for _, b in ipairs(BONES) do
    local i = GetEntityBoneIndexByName(veh, b)
    if i ~= -1 then
      UseParticleFxAsset('veh_xs_vehicle_mods')
      fx[#fx + 1] = StartParticleFxLoopedOnEntityBone('veh_nitrous', veh, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, i, 1.3, false, false, false)
    end
  end
end

RegisterCommand('+girotlift', function() lift = true end, false)
RegisterCommand('-girotlift', function() lift = false end, false)
RegisterKeyMapping('+girotlift', "G'IROT vertikal soplolar", 'keyboard', 'H')

CreateThread(function()
  while true do
    local ped = PlayerPedId()
    local veh = GetVehiclePedIsIn(ped, false)
    if veh == 0 or GetEntityModel(veh) ~= MODEL or GetPedInVehicleSeat(veh, -1) ~= ped then
      stopFx(); Wait(400)
    else
      Wait(0)
      local dt, v = GetFrameTime(), GetEntityVelocity(veh)
      local f, speed = GetEntityForwardVector(veh), GetEntitySpeed(veh)
      local ground = IsVehicleOnAllWheels(veh)
      local engine = GetIsVehicleEngineRunning(veh)
      local boost = engine and gas > 0.0 and IsControlPressed(0, 21)
      if boost then
        startFx(veh); gas = math.max(0.0, gas - dt)
        if speed < VMAX then
          local a = ACCEL * dt
          v = vector3(v.x + f.x * a, v.y + f.y * a, v.z + f.z * a)
        end
      else
        stopFx()
      end
      if engine and lift and gas > 0.0 then
        gas = math.max(0.0, gas - dt * 1.5); v = vector3(v.x, v.y, v.z + 16.0 * dt)
      elseif ground and speed > 10.0 then
        v = vector3(v.x, v.y, v.z - DOWN_G * 9.81 * math.min(1.0, (speed / 83.3) ^ 2) * dt)
      end
      if boost or lift or (ground and speed > 10.0) then SetEntityVelocity(veh, v.x, v.y, v.z) end
      if not boost and not lift then gas = math.min(CAP, gas + RECHARGE * dt) end
      SetEntityMaxSpeed(veh, VMAX + 5.0)
      -- COPV zaxira ko'rsatkichi
      DrawRect(0.5, 0.965, 0.16, 0.010, 8, 12, 16, 170)
      DrawRect(0.42 + 0.08 * gas / CAP, 0.965, 0.16 * gas / CAP, 0.006, 20, 200, 255, 230)
    end
  end
end)

AddEventHandler('onResourceStop', function(r) if r == GetCurrentResourceName() then stopFx() end end)
