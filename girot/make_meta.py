"""Har model uchun FiveM/GTA V data fayllari. python3 make_meta.py"""
import os
H = os.path.dirname(os.path.abspath(__file__))
# fInitialDriveForce ~ g'ildirakdagi tezlanish (g), fInitialDriveMaxFlatVel km/soat (o'yin birliklarida)
CARS = {
 "gx1_street": dict(m="gx1street", t="G'IROT GX1 Street", mass=1420, drag=7.2, com=(0, -.02, -.10), gears=8, force=.395, flat=165, brake=1.15, tmax=2.62, tmin=2.45, lat=22.5, bias=.42, tank=58, price=145000, cls="VC_SPORT", bf=.56, ws=(.255, .267), sound="NEO"),
 "gx1_aero": dict(m="gx1aero", t="G'IROT GX1 Aero-Thrust", mass=1650, drag=6.4, com=(0, 0, -.15), gears=7, force=.52, flat=205, brake=1.7, tmax=3.05, tmin=2.85, lat=24., bias=.45, tank=60, price=1900000, cls="VC_SUPER", bf=.55, ws=(.255, .267), sound="NERO"),
 "gx05_apex": dict(m="gx05apex", t="G'IROT GX05 Apex-X", mass=1380, drag=4.6, com=(0, .02, -.18), gears=8, force=.82, flat=365, brake=2.2, tmax=3.35, tmin=3.1, lat=25., bias=.48, tank=70, price=4500000, cls="VC_SUPER", bf=.54, ws=(.257, .270), sound="KRIEGER"),
}
DIR = {"gx1_street": "gx1_street", "gx1_aero": "gx1_aero_thrust", "gx05_apex": "gx05_apex_x"}
THR = {  # reaktiv tizim: nishon tezlanish (m/s^2), chegara tezlik, zaxira (s)
 "gx1_aero": dict(a=25.3, vmax=430, cap=6., rech=.45, down=2.1, hover=True, n=4),
 "gx05_apex": dict(a=31.6, vmax=560, cap=9., rech=.6, down=3.2, hover=True, n=4),
}
v = lambda n, x: f'      <{n} value="{x:.6f}" />'


def handling(c):
    L = [f"      <handlingName>{c['m'].upper()}</handlingName>", v("fMass", c["mass"]), v("fInitialDragCoeff", c["drag"]), v("fPercentSubmerged", 85),
         '      <vecCentreOfMassOffset x="%.6f" y="%.6f" z="%.6f" />' % c["com"], '      <vecInertiaMultiplier x="1.200000" y="1.300000" z="1.500000" />',
         v("fDriveBiasFront", c["bias"]), f'      <nInitialDriveGears value="{c["gears"]}" />', v("fInitialDriveForce", c["force"]), v("fDriveInertia", 1.2),
         v("fClutchChangeRateScaleUpShift", 7), v("fClutchChangeRateScaleDownShift", 7), v("fInitialDriveMaxFlatVel", c["flat"]), v("fBrakeForce", c["brake"]), v("fBrakeBiasFront", c["bf"]),
         v("fHandBrakeForce", .8), v("fSteeringLock", 38), v("fTractionCurveMax", c["tmax"]), v("fTractionCurveMin", c["tmin"]), v("fTractionCurveLateral", c["lat"]), v("fTractionSpringDeltaMax", .13),
         v("fLowSpeedTractionLossMult", .3 if c["cls"] == "VC_SPORT" else .0), v("fCamberStiffnesss", 0), v("fTractionBiasFront", .488), v("fTractionLossMult", 1),
         v("fSuspensionForce", 3.2), v("fSuspensionCompDamp", 1.9), v("fSuspensionReboundDamp", 2.6), v("fSuspensionUpperLimit", .06), v("fSuspensionLowerLimit", -.08), v("fSuspensionRaise", 0), v("fSuspensionBiasFront", .49),
         v("fAntiRollBarForce", .9), v("fAntiRollBarBiasFront", .56), v("fRollCentreHeightFront", .34), v("fRollCentreHeightRear", .34),
         v("fCollisionDamageMult", .7), v("fWeaponDamageMult", 1), v("fDeformationDamageMult", .7), v("fEngineDamageMult", 1.5), v("fPetrolTankVolume", c["tank"]), v("fOilVolume", 6),
         v("fSeatOffsetDistX", 0), v("fSeatOffsetDistY", 0), v("fSeatOffsetDistZ", 0), f'      <nMonetaryValue value="{c["price"]}" />',
         "      <strModelFlags>440010</strModelFlags>", "      <strHandlingFlags>20000</strHandlingFlags>", "      <strDamageFlags>0</strDamageFlags>", "      <AIHandling>SPORTS_CAR</AIHandling>",
         '      <SubHandlingData>\n        <Item type="CCarHandlingData">', v("fBackEndPopUpCarImpulseMult", .1).replace("      ", "          "), v("fBackEndPopUpBuildingImpulseMult", .03).replace("      ", "          "), v("fBackEndPopUpMaxDeltaSpeed", .6).replace("      ", "          "),
         '        </Item>\n        <Item type="NULL" />\n        <Item type="NULL" />\n      </SubHandlingData>']
    return '<?xml version="1.0" encoding="UTF-8"?>\n<CHandlingDataMgr>\n  <HandlingData>\n    <Item type="CHandlingData">\n' + "\n".join(L) + "\n    </Item>\n  </HandlingData>\n</CHandlingDataMgr>\n"


def vehicles(c):
    z = lambda n: f'      <{n} x="0.000000" y="0.000000" z="0.000000" />'
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<CVehicleModelInfo__InitDataList>
  <residentTxd>vehshare</residentTxd>
  <residentAnims />
  <InitDatas>
    <Item>
      <modelName>{c["m"]}</modelName>
      <txdName>{c["m"]}</txdName>
      <handlingId>{c["m"].upper()}</handlingId>
      <gameName>{c["m"].upper()}</gameName>
      <vehicleMakeName>GIROT</vehicleMakeName>
      <expressionDictName>null</expressionDictName>
      <expressionName>null</expressionName>
      <animConvRoofDictName>null</animConvRoofDictName>
      <animConvRoofName>null</animConvRoofName>
      <animConvRoofWindowsAffected />
      <ptfxAssetName>null</ptfxAssetName>
      <audioNameHash>{c["sound"]}</audioNameHash>
      <layout>LAYOUT_LOW</layout>
      <coverBoundOffsets>ZENTORNO_COVER_OFFSET_INFO</coverBoundOffsets>
      <explosionInfo>EXPLOSION_INFO_DEFAULT</explosionInfo>
      <scenarioLayout />
      <cameraName>FOLLOW_CHEETAH_CAMERA</cameraName>
      <aimCameraName>DEFAULT_THIRD_PERSON_VEHICLE_AIM_CAMERA</aimCameraName>
      <bonnetCameraName>VEHICLE_BONNET_CAMERA_LOW</bonnetCameraName>
      <povCameraName>REDUCED_NEAR_CLIP_POV_CAMERA</povCameraName>
      <FirstPersonDriveByIKOffset x="0.000000" y="-0.060000" z="-0.040000" />
{z("FirstPersonDriveByUnarmedIKOffset")}
{z("FirstPersonProjectileDriveByIKOffset")}
{z("FirstPersonProjectileDriveByPassengerIKOffset")}
      <FirstPersonMobilePhoneOffset x="0.136000" y="0.213000" z="0.525000" />
      <FirstPersonPassengerMobilePhoneOffset x="0.136000" y="0.123000" z="0.425000" />
      <PovCameraOffset x="0.000000" y="-0.190000" z="0.615000" />
{z("PovCameraVerticalAdjustmentForRollCage").replace('x="0.000000" y="0.000000" z="0.000000"', 'value="0.000000"')}
{z("PovPassengerCameraOffset")}
{z("PovRearPassengerCameraOffset")}
      <vfxInfoName>VFXVEHICLEINFO_CAR_GENERIC</vfxInfoName>
      <shouldUseCinematicViewMode value="true" />
      <shouldCameraTransitionOnClimbUpDown value="false" />
      <shouldCameraIgnoreExiting value="false" />
      <AllowPretendOccupants value="true" />
      <AllowJoyriding value="true" />
      <AllowSundayDriving value="true" />
      <AllowBodyColorMapping value="true" />
      <wheelScale value="{c["ws"][0]:.6f}" />
      <wheelScaleRear value="{c["ws"][1]:.6f}" />
      <dirtLevelMin value="0.000000" />
      <dirtLevelMax value="0.300000" />
      <envEffScaleMin value="0.000000" />
      <envEffScaleMax value="1.000000" />
      <envEffScaleMin2 value="0.000000" />
      <envEffScaleMax2 value="1.000000" />
      <damageMapScale value="0.300000" />
      <damageOffsetScale value="0.300000" />
      <diffuseTint value="0x00FFFFFF" />
      <steerWheelMult value="1.000000" />
      <HDTextureDist value="5.000000" />
      <lodDistances content="float_array">
        15.000000
        30.000000
        70.000000
        140.000000
        500.000000
        500.000000
      </lodDistances>
      <minSeatHeight value="0.800" />
      <identicalModelSpawnDistance value="20" />
      <maxNumOfSameColor value="10" />
      <defaultBodyHealth value="1000.000000" />
      <pretendOccupantsScale value="1.000000" />
      <visibleSpawnDistScale value="1.000000" />
      <trackerPathWidth value="2.000000" />
      <weaponForceMult value="1.000000" />
      <frequency value="10" />
      <swankness>SWANKNESS_5</swankness>
      <maxNum value="2" />
      <flags>FLAG_SPORTS FLAG_RICH_CAR FLAG_NO_BROKEN_DOWN_SCENARIO FLAG_RECESSED_TAILLIGHT_CORONAS FLAG_NO_HEAVY_BRAKE_ANIMATION</flags>
      <type>VEHICLE_TYPE_CAR</type>
      <plateType>VPT_BACK_PLATES</plateType>
      <dashboardType>VDT_SUPERGT</dashboardType>
      <vehicleClass>{c["cls"]}</vehicleClass>
      <wheelType>VWT_HIEND</wheelType>
      <trailers />
      <additionalTrailers />
      <drivers />
      <extraIncludes />
      <doorsWithCollisionWhenClosed />
      <driveableDoors />
      <bumpersNeedToCollideWithMap value="false" />
      <needsRopeTexture value="false" />
      <requiredExtras />
      <rewards />
      <cinematicPartCamera>
        <Item>WHEEL_FRONT_RIGHT_CAMERA</Item>
        <Item>WHEEL_FRONT_LEFT_CAMERA</Item>
        <Item>WHEEL_REAR_RIGHT_CAMERA</Item>
        <Item>WHEEL_REAR_LEFT_CAMERA</Item>
      </cinematicPartCamera>
      <NmBraceOverrideSet />
{z("buoyancySphereOffset")}
      <buoyancySphereSizeScale value="1.000000" />
      <pOverrideRagdollThreshold type="NULL" />
      <firstPersonDrivebyData>
        <Item>LOW_FRONT_LEFT</Item>
        <Item>LOW_FRONT_RIGHT</Item>
      </firstPersonDrivebyData>
    </Item>
  </InitDatas>
  <txdRelationships>
    <Item>
      <parent>vehicles_banshee_interior</parent>
      <child>{c["m"]}</child>
    </Item>
  </txdRelationships>
</CVehicleModelInfo__InitDataList>
'''


PAL = {"gx1_street": (64, 0, 73, 12), "gx1_aero": (3, 0, 111, 12), "gx05_apex": (111, 0, 111, 12)}


def carvar(k, c):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<CVehicleModelInfoVariation>
  <variationData>
    <Item>
      <modelName>{c["m"]}</modelName>
      <colors>
        <Item>
          <indices content="char_array">
            {PAL[k][0]}
            {PAL[k][1]}
            {PAL[k][2]}
            {PAL[k][3]}
          </indices>
          <liveries />
        </Item>
      </colors>
      <kits>
        <Item>0_default_modkit</Item>
      </kits>
      <windowsWithExposedEdges />
      <plateProbabilities>
        <Probabilities>
          <Item>
            <Name>Standard White</Name>
            <Value value="100" />
          </Item>
        </Probabilities>
      </plateProbabilities>
      <lightSettings value="1" />
      <sirenSettings value="0" />
    </Item>
  </variationData>
</CVehicleModelInfoVariation>
'''


def manifest(k, c):
    s = "client_scripts { 'names.lua', 'thrust.lua' }" if k in THR else "client_script 'names.lua'"
    return f"""fx_version 'cerulean'
game 'gta5'

name '{c["m"]}'
description "{c["t"]}"
version '1.0.0'

files {{ 'data/handling.meta', 'data/vehicles.meta', 'data/carvariations.meta' }}

data_file 'HANDLING_FILE' 'data/handling.meta'
data_file 'VEHICLE_METADATA_FILE' 'data/vehicles.meta'
data_file 'VEHICLE_VARIATION_FILE' 'data/carvariations.meta'

{s}
"""


def thrust(c, t):
    return f"""-- {c["t"]}: sovuq gazli reaktiv itarish, vakuum downforce, vertikal sakrash
-- LEFT SHIFT = reaktiv itarish   |   H (o'zgartirsa bo'ladi) = vertikal soplolar
local MODEL   = `{c["m"]}`
local ACCEL   = {t["a"]}     -- m/s^2 (0-100 km/soat = {27.78 / t["a"]:.2f} s)
local VMAX    = {t["vmax"]} / 3.6  -- boost chegarasi, m/s
local CAP     = {t["cap"]}      -- COPV zaxirasi, soniya
local RECHARGE = {t["rech"]}   -- soniyada tiklanadigan zaxira
local DOWN_G  = {t["down"]}      -- 300 km/soatdagi qo'shimcha yopishish (g)
local BONES   = {{ 'exhaust', 'exhaust_2', 'exhaust_3', 'exhaust_4' }}
local gas, fx, lift = CAP, {{}}, false

local function stopFx()
  for _, h in ipairs(fx) do StopParticleFxLooped(h, false) end
  fx = {{}}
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
"""


for k, c in CARS.items():
    d = os.path.join(H, DIR[k], "fivem"); os.makedirs(d + "/data", exist_ok=True); os.makedirs(d + "/stream", exist_ok=True)
    W = lambda n, s: open(os.path.join(d, n), "w", encoding="utf-8").write(s)
    W("data/handling.meta", handling(c)); W("data/vehicles.meta", vehicles(c)); W("data/carvariations.meta", carvar(k, c)); W("fxmanifest.lua", manifest(k, c))
    W("names.lua", f"""AddTextEntry('{c["m"].upper()}', "{c["t"].replace("G'IROT ", "")}")\nAddTextEntry('GIROT', "G'IROT")\n""")
    W("stream/BU_YERGA.txt", f"{c['m']}.yft va {c['m']}_hi.yft fayllarini shu yerga qo'ying (qo'llanma: ../../../README.md)\n")
    if k in THR: W("thrust.lua", thrust(c, THR[k]))
