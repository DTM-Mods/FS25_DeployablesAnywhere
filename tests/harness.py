"""A small stand-in for Farming Simulator 25, enough to run the mod's real script offline.

The shipped script (scripts/DeployablesAnywhere.lua, the only one in modDesc) is loaded unchanged into Lua 5.1
(the lupa package) on top of stubs for the engine globals it touches: the construction brushes, the cursor, the
construction screen, the input binding, the camera and terrain, BuyPlaceableData, the farmland and access checks,
the sell and fence events and the mission. The stubs behave like the game where the mod depends on it (the
placement check calls the access check and the placeable's own checks, the cursor records its messages, fence
events remove segments) and record what the mod passes to them.

Tests use `test` to register themselves, `check` to assert, and `new_game()` for a fresh game with the mod loaded.
"""
import pathlib
import re
import xml.etree.ElementTree as ET

try:
    import lupa.lua51 as lupa_lua  # lupa 2.x ships several Lua versions; the game runs 5.1
except ImportError:  # pragma: no cover - older lupa with one embedded Lua
    import lupa as lupa_lua

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODDESC = ET.parse(ROOT / "modDesc.xml").getroot()
SCRIPTS = [f.get("filename") for f in MODDESC.find("extraSourceFiles")]
ACTIONS = [a.get("name") for a in MODDESC.find("actions")]

# GIANTS Lua has `continue`, Lua 5.1 doesn't: the copy the tests load turns it into an empty `do end`, the way
# DTM-Mods/.github ci/fs25_mod.py does in its Lua check. The shipped files are never changed.
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def near(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol


def l10n(lang):
    """The texts of translations/translation_<lang>.xml as a dict."""
    root = ET.parse(ROOT / f"translations/translation_{lang}.xml").getroot()
    return {t.get("name"): t.get("text") for t in root.iter("text")}


# Texts of the game itself that the stubs' error tables point at
GAME_TEXTS = {
    "warning_landNotOwned": "Land is not owned by you",
    "warning_restrictedArea": "Restricted area",
    "warning_collision": "Collides with another object",
    "warning_displacement": "Terrain cannot be leveled here",
    "warning_slotFull": "Slot text",
    "warning_areaBlocked": "Area text",
}

GAME = r"""
logs = {}
function print(s) logs[#logs + 1] = tostring(s) end
local function logf(prefix) return function(fmt, ...) logs[#logs + 1] = prefix .. string.format(fmt, ...) end end
Logging = {warning = logf("Warning: "), info = logf("Info: "), error = logf("Error: ")}
function logged(text)
    for _, l in ipairs(logs) do if string.find(l, text, 1, true) then return l end end
    return nil
end

g_currentModName = "FS25_DeployablesAnywhere"
g_time = 1000
GS_PRIO_HIGH = 3
GS_PRIO_NORMAL = 2

Utils = {
    overwrittenFunction = function(old, new) return function(self, ...) return new(self, old, ...) end end,
    appendedFunction = function(old, new)
        if old == nil then return new end
        return function(...) old(...) new(...) end
    end,
    prependedFunction = function(old, new)
        if old == nil then return new end
        return function(...) new(...) return old(...) end
    end,
}

-- GIANTS' Class: instances get {__index = class}, a class's metatable has __index = its base class
function Class(members, baseClass)
    members = members or {}
    if baseClass ~= nil then setmetatable(members, {__index = baseClass}) end
    return {__index = members}
end
function newInstance(class, fields) return setmetatable(fields or {}, {__index = class}) end

listeners = {}
function addModEventListener(l) listeners[#listeners + 1] = l end

-- texts
TEXTS = {}
g_i18n = {}
function g_i18n:getText(key) return TEXTS[key] or ("missing:" .. tostring(key)) end
function g_i18n:formatMoney(v) return "$" .. string.format("%d", v) end

-- input
InputAction = {}
inputEvents, inputEventList, nextEventId = {}, {}, 100
registerReturnsNoId = false
g_inputBinding = {}
function g_inputBinding:registerActionEvent(action, target, callback, triggerUp, triggerDown, triggerAlways, startActive)
    if registerReturnsNoId then return false, nil end
    nextEventId = nextEventId + 1
    local e = {id = nextEventId, action = action, target = target, callback = callback, triggerUp = triggerUp,
        triggerDown = triggerDown, triggerAlways = triggerAlways, startActive = startActive}
    inputEvents[action] = e
    inputEventList[#inputEventList + 1] = e
    inputEvents[e.id] = e
    return true, e.id
end
function g_inputBinding:setActionEventText(id, text) inputEvents[id].text = text end
function g_inputBinding:setActionEventTextPriority(id, prio) inputEvents[id].priority = prio end
function press(actionName, value)
    local e = inputEvents[actionName]
    return e.callback(e.target, actionName, value)
end
function helpText(actionName) return inputEvents[actionName] ~= nil and inputEvents[actionName].text or nil end

-- the mission
FarmManager = {SPECTATOR_FARM_ID = 0}
MoneyType = {SHOP_PROPERTY_SELL = "SHOP_PROPERTY_SELL", OTHER = "OTHER", SHOP_PROPERTY_BUY = "SHOP_PROPERTY_BUY"}
moneyAdded = {}
g_currentMission = {money = 100000, farmId = 1, placeableSystem = {placeables = {}},
    slotSystem = {free = true}}
function g_currentMission.slotSystem:hasEnoughSlots(storeItem) self.askedFor = storeItem return self.free end
function g_currentMission:getMoney() return self.money end
function g_currentMission:getFarmId() return self.farmId end
function g_currentMission:addMoney(amount, farmId, moneyType, addChange, showChange)
    moneyAdded[#moneyAdded + 1] = {amount = amount, farmId = farmId, moneyType = moneyType, addChange = addChange,
        showChange = showChange}
end
function g_currentMission:getPlayerByConnection(connection) return connection.player end
function newConnection(isServerConnection, farmId)
    local player = farmId ~= nil and {farmId = farmId} or nil
    return {player = player, getIsServer = function() return isServerConnection end}
end

-- camera and terrain
CAMERA = {dir = {0, 0, -1}, up = {0, 1, 0}}
function getCamera() return 77 end
function localDirectionToWorld(node, x, y, z)
    if node ~= 77 then error("not the camera") end
    if x == 0 and y == 0 and z == -1 then return CAMERA.dir[1], CAMERA.dir[2], CAMERA.dir[3] end
    if x == 0 and y == 1 and z == 0 then return CAMERA.up[1], CAMERA.up[2], CAMERA.up[3] end
    error("unexpected direction")
end
g_terrainNode = 5
terrainCalls = {}
function getTerrainHeightAtWorldPos(node, x, y, z)
    terrainCalls[#terrainCalls + 1] = {node = node, x = x, y = y, z = z}
    return 42
end

-- placeables: the location checks read fields, so a test can make one fail
Placeable = {}
function Placeable:getCanBePlacedAt() if self.cannotPlaceAt then return false, "Own check says no" end return true end
function Placeable:getIsOnOwnedFarmland() return not self.notOwned end
function Placeable:getIsAreaOwnedByFarm() return not self.areaNotOwned end
function Placeable:getCanBePlacedInWater() return not self.inWater end
function Placeable:getHasOverlap() return self.overlap == true end
function Placeable:getHasOverlapWithZones() return self.zones == true end
function Placeable:getHasOverlapWithPlaces() return self.places == true end
function Placeable:getIsAreaBlocked() return self.blocked == true end
function Placeable:getHasOverlapWithDensityHeight() return self.density == true end
function Placeable:getOwnerFarmId() return self.farmId end
function Placeable:getFence() return self.fence end
function newPlaceable(fields) return newInstance(Placeable, fields) end
LOCATION_FUNCTIONS = {"getCanBePlacedAt", "getIsOnOwnedFarmland", "getIsAreaOwnedByFarm", "getCanBePlacedInWater",
    "getHasOverlap", "getHasOverlapWithZones", "getHasOverlapWithPlaces", "getIsAreaBlocked",
    "getHasOverlapWithDensityHeight"}

-- the cursor
GuiTopDownCursor = {}
function GuiTopDownCursor:setMessage(message, ...)
    self.message = message
    self.messages[#self.messages + 1] = message
end
function GuiTopDownCursor:setErrorMessage(...)
    self.errors[#self.errors + 1] = {n = select("#", ...), ...}
end
function GuiTopDownCursor:getPosition() return self.x, self.y, self.z end
function GuiTopDownCursor:getHitPlaceable() return self.hit, "hitExtra" end
function newCursor(x, y, z) return newInstance(GuiTopDownCursor, {x = x, y = y, z = z, messages = {}, errors = {}}) end

-- brushes and their error tables
ConstructionBrush = {
    ERROR = {LAND_NOT_OWNED = 1, NO_PERMISSION = 2, RESTRICTED_AREA = 3, STORE_PLACE = 4, SPAWN_PLACE = 5,
        AREA_BLOCKED = 40},
    ERROR_MESSAGES = {[1] = "warning_landNotOwned", [3] = "warning_restrictedArea", [40] = "warning_areaBlocked"},
}
Class(ConstructionBrush)
function ConstructionBrush:verifyAccess(x, y, z)
    self.accessCalls = (self.accessCalls or 0) + 1
    return self.accessError, self.accessExtra
end
function ConstructionBrush:update(dt) end
function ConstructionBrush:onButtonPrimary() end
function ConstructionBrush:onButtonSecondary()
    secondaryCalls[#secondaryCalls + 1] = DeployablesAnywhere.isSelling()
end
secondaryCalls = {}

ConstructionBrushPlaceable = {
    ERROR = {PLACEABLE_COLLISION = 10, NOT_ENOUGH_MONEY = 11, NOT_ENOUGH_SLOTS = 12, CANNOT_BE_BOUGHT = 13,
        IN_WATER = 14, LIMIT_REACHED = 15, CANNOT_BE_PLACED_AT = 16, DISPLACEMENT_NOT_POSSIBLE = 17,
        DENSITY_HEIGHT = 18, SLOT_FULL = 40},
    ERROR_MESSAGES = {[10] = "warning_collision", [17] = "warning_displacement", [40] = "warning_slotFull"},
}
Class(ConstructionBrushPlaceable, ConstructionBrush)

-- the game's placement check: access first, then the placeable's location checks, then money and slots
function ConstructionBrushPlaceable:verifyPlacement(x, y, z, rotY)
    self.verifyRuns = (self.verifyRuns or 0) + 1
    local p = self.placeable
    if type(p) == "table" then
        local seen = {}
        for _, name in ipairs(LOCATION_FUNCTIONS) do
            if p[name] ~= nil then seen[name] = {p[name](p)} end
        end
        self.seenPerRun = self.seenPerRun or {}
        self.seenPerRun[self.verifyRuns] = seen
    end
    local err, msg = self:verifyAccess(x, y, z)
    if err ~= nil then return err, msg end
    local E, EB = ConstructionBrushPlaceable.ERROR, ConstructionBrush.ERROR
    if type(p) == "table" then
        if p.getIsOnOwnedFarmland ~= nil and not p:getIsOnOwnedFarmland() then return EB.LAND_NOT_OWNED end
        if p.getIsAreaOwnedByFarm ~= nil and not p:getIsAreaOwnedByFarm() then return EB.LAND_NOT_OWNED end
        if p.getHasOverlap ~= nil and p:getHasOverlap() then return E.PLACEABLE_COLLISION end
        if p.getHasOverlapWithZones ~= nil and p:getHasOverlapWithZones() then return EB.RESTRICTED_AREA end
        if p.getHasOverlapWithPlaces ~= nil and p:getHasOverlapWithPlaces() then return EB.STORE_PLACE end
        if p.getCanBePlacedInWater ~= nil and not p:getCanBePlacedInWater() then return E.IN_WATER end
        if p.getIsAreaBlocked ~= nil and p:getIsAreaBlocked() then return EB.SPAWN_PLACE end
        if p.getHasOverlapWithDensityHeight ~= nil and p:getHasOverlapWithDensityHeight() then return E.DENSITY_HEIGHT end
        if p.getCanBePlacedAt ~= nil then
            local ok, message = p:getCanBePlacedAt()
            if not ok then return E.CANNOT_BE_PLACED_AT, message end
        end
    end
    if self.extraErrors ~= nil and self.extraErrors[self.verifyRuns] ~= nil then
        return self.extraErrors[self.verifyRuns], self.extraMessage
    end
    if self.laterError ~= nil then return self.laterError end
    if g_currentMission:getMoney() < self:getPrice() then return E.NOT_ENOUGH_MONEY end
    if self.storeItem ~= nil and not g_currentMission.slotSystem:hasEnoughSlots(self.storeItem) then
        return E.NOT_ENOUGH_SLOTS
    end
    return nil, "noError"
end
function ConstructionBrushPlaceable:getPrice() return self.price or 0 end
function ConstructionBrushPlaceable:updatePlaceablePosition()
    self.updateSawLevelingError = self.displacementError or false
    if self.newLevelingError ~= nil then self.displacementError = self.newLevelingError end
    if self.failUpdate then error("game update failed", 0) end
    if self.cursor ~= nil then self.cursor:setMessage(self.message or g_i18n:formatMoney(self:getPrice())) end
    return "updated", "updateExtra"
end
function ConstructionBrushPlaceable:onButtonPrimary()
    self.clicks = (self.clicks or 0) + 1
    self.clickSawLevelingError = self.displacementError or false
    if self.failClick then error("game click failed", 0) end
    return "clicked", "clickExtra"
end
function ConstructionBrushPlaceable:getDisplacementCost() return 250, "costExtra" end
function ConstructionBrushPlaceable:getSnappedPosition(x, y, z)
    self.snapIn = {x, y, z}
    return x, y, z, "snapExtra"
end
function ConstructionBrushPlaceable:getSnappedRotation(rotY)
    if self.rotationResult ~= nil then return self.rotationResult, "rotExtra" end
    return rotY or 0.5, "rotExtra"
end
function ConstructionBrushPlaceable:activate() self.activated = (self.activated or 0) + 1 end

-- husbandries: own getSnappedPosition that calls the base class's (the subclass guard)
ConstructionBrushHusbandry = {}
Class(ConstructionBrushHusbandry, ConstructionBrushPlaceable)
function ConstructionBrushHusbandry:getSnappedPosition(x, y, z)
    return ConstructionBrushPlaceable.getSnappedPosition(self, x, y, z)
end

ConstructionBrushNewFence = {ERROR = {FENCE_ANGLE = 20, FENCE_NO_PERMISSION = 21}}
Class(ConstructionBrushNewFence, ConstructionBrush)
function ConstructionBrushNewFence:validateCurrentSegment()
    self.validateRuns = (self.validateRuns or 0) + 1
    for _, m in ipairs(self.segmentErrors or {}) do self.cursor:setErrorMessage(m, "second", 3) end
    return self.segmentValid == true, "validateExtra"
end
function newSegment(startX, price)
    local s = {startX = startX, price = price}
    function s:getStartPos() return self.startX, 0, 0 end
    if price ~= nil then function s:getPrice() return self.price end end
    return s
end

ConstructionBrushFence = {}
Class(ConstructionBrushFence, ConstructionBrush)
ConstructionBrushTree = {}
Class(ConstructionBrushTree, ConstructionBrush)
function ConstructionBrushTree:verifyAccess(x, y, z) return self.accessError end   -- its own, not the base class's
ConstructionBrushLandscaping = {}
Class(ConstructionBrushLandscaping, ConstructionBrush)

-- the sell brush
destructCalls = {}
ConstructionBrushDestruct = {SOME_VALUE = 5}
Class(ConstructionBrushDestruct, ConstructionBrush)
local function recordDestruct(name, self)
    destructCalls[#destructCalls + 1] = {name = name, selling = DeployablesAnywhere.isSelling(),
        depth = DeployablesAnywhere.sellingDepth}
end
function ConstructionBrushDestruct.new(subclass_mt, cursor)
    recordDestruct("new")
    return newInstance(ConstructionBrushDestruct, {cursor = cursor})
end
function ConstructionBrushDestruct:activate() recordDestruct("activate", self) end
function ConstructionBrushDestruct:deactivate() recordDestruct("deactivate", self) end
function ConstructionBrushDestruct:delete() recordDestruct("delete", self) end
function ConstructionBrushDestruct:update(dt) recordDestruct("update", self) end
function ConstructionBrushDestruct:onButtonPrimary()
    recordDestruct("onButtonPrimary", self)
    local hit = self.cursor ~= nil and self.cursor:getHitPlaceable() or nil
    self.hitOwned = hit ~= nil and hit:getIsOnOwnedFarmland()
    if self.nested then self:update(0) end
    if self.fail then error("sell click failed", 0) end
    return "sellClicked", "sellExtra"
end

-- land checks of the game: not your land, owned by farm 7
AccessHandler = {}
function AccessHandler:canFarmAccessLand(farmId, x, z) return false end
FarmlandManager = {}
function FarmlandManager:getIsOwnedByFarmAlongLine(...) return false end
function FarmlandManager:getIsOwnedByFarmAtWorldPosition(...) return false end
function FarmlandManager:getCanAccessLandAtWorldPosition(...) return false end
function FarmlandManager:getOwnerIdAtWorldPosition(...) return 7 end
function FarmlandManager:getFarmlandOwner(...) return 7 end
g_farmlandManager = newInstance(FarmlandManager)
accessHandler = newInstance(AccessHandler)

-- events
SellPlaceableEvent = {}
function SellPlaceableEvent:run(connection)
    local p = self.placeable
    self.sawOwned = type(p) == "table" and p.getIsOnOwnedFarmland ~= nil and p:getIsOnOwnedFarmland()
    return "sold", "soldExtra"
end
local function fenceDelete(self, connection)
    local fp = self.fencePlaceable
    for i, price in pairs(self.newPrices or {}) do fp.fence.segments[i].price = price end
    for _, i in ipairs(self.removeSegments or {}) do table.remove(fp.fence.segments, i) end
    if self.deleteFence then fp.isDeleted = true end
    if self.removeFromList then
        local list = g_currentMission.placeableSystem.placeables
        for i = #list, 1, -1 do if list[i] == fp then table.remove(list, i) end end
    end
    return "fenceRun", "fenceExtra"
end
FenceRequestDeleteSegmentPartEvent = {run = fenceDelete}
FenceRequestDeleteSegmentEvent = {run = fenceDelete}
function newFence(farmId, prices)
    local segments = {}
    for i, price in ipairs(prices) do segments[i] = newSegment(0, price) end
    local fp = newPlaceable({farmId = farmId, fence = {segments = segments}})
    local list = g_currentMission.placeableSystem.placeables
    list[#list + 1] = fp
    return fp
end

-- buying
BuyPlaceableData = {}
function BuyPlaceableData:writeStream(streamId, connection) self.written = self.modifyTerrain end
function BuyPlaceableData:buy() self.bought = self.modifyTerrain end
function newBuyData() return newInstance(BuyPlaceableData, {modifyTerrain = true}) end

-- the construction screen
ConstructionScreen = {}
function ConstructionScreen:registerBrushActionEvents()
    self.gameRegistered = (self.gameRegistered or 0) + 1
    self.gameRegisteredAfterMod = DeployablesAnywhere.eventIds[ACTION_NAMES[1]] ~= nil
end
function ConstructionScreen:onClose()
    self.gameClosed = (self.gameClosed or 0) + 1
    self.closeSawEnabled = DeployablesAnywhere.isEnabled
end
function newScreen(brush, withEvents)
    local screen = newInstance(ConstructionScreen, {brush = brush})
    if withEvents ~= false then screen.brushEvents = {} end
    g_constructionScreen = screen
    return screen
end

-- helpers for tests
function newBrush(class, fields)
    fields = fields or {}
    if fields.cursor == nil and not fields.noCursor then fields.cursor = newCursor(1, 2, 3) end
    return newInstance(class, fields)
end
function selectBrush(brush)
    local screen = newScreen(brush)
    screen:registerBrushActionEvents()
    return screen
end
function keys(t) local out = {} for k in pairs(t) do out[#out + 1] = k end table.sort(out) return out end
"""


class Game:
    """The game with the mod loaded."""

    def __init__(self, lua):
        self.lua = lua
        self.g = lua.globals()

    @property
    def da(self):
        return self.g.DeployablesAnywhere

    def run(self, code):
        return self.lua.execute(code)

    def ev(self, expr):
        return self.lua.eval(expr)

    def logged(self, text):
        return self.g.logged(text)

    def logs(self):
        return list(self.ev("logs").values())

    def load_script(self):
        load_script(self.lua, SCRIPTS[0])

    def load_map(self):
        self.run("DeployablesAnywhere:loadMap('map')")

    def lua_list(self, expr):
        t = self.ev(expr)
        return [t[i] for i in range(1, len(t) + 1)] if t is not None else None


def load_script(lua, rel):
    src = (ROOT / rel).read_text(encoding="utf-8")
    src = CONTINUE_RE.sub("do end", src)
    run = lua.eval("function(src, name) local fn, err = loadstring(src, name) if fn == nil then error(err, 0) end fn() end")
    run(src, "@" + rel)


def new_game(setup=None, load_map=True):
    """A fresh game with the mod loaded. `setup` is Lua run after the stubs and before the mod's script."""
    lua = lupa_lua.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(GAME)
    g = lua.globals()
    texts = g.TEXTS
    for k, v in {**GAME_TEXTS, **l10n("en")}.items():
        texts[k] = v
    for i, name in enumerate(ACTIONS, 1):
        g.InputAction[name] = name
    lua.execute("ACTION_NAMES = {" + ", ".join(f'"{a}"' for a in ACTIONS) + "}")
    if setup:
        lua.execute(setup)
    for rel in SCRIPTS:
        load_script(lua, rel)
    game = Game(lua)
    if load_map:
        game.load_map()
    return game
