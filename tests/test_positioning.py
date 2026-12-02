"""Precise positioning (docs/specs/positioning.md, POS): no flattening, nudge, height, rotation, key repeat, reset."""
import math

from harness import check, near, new_game, test


def placeable_game(fields=""):
    game = new_game()
    game.run(f"p = newPlaceable({{{fields}}}); b = newBrush(ConstructionBrushPlaceable, {{placeable = p}}); "
             "screen = selectBrush(b)")
    return game


def adjust(game):
    return {k: game.ev(f"DeployablesAnywhere.adjust.{k}") for k in ("x", "y", "z", "rotY")}


@test
def no_leveling_toggles_for_placeable_brushes_only():
    game = placeable_game()
    check(game.ev("DeployablesAnywhere.isNoLeveling") is False, "POS-001 placing without flattening is off at load")
    game.run("press('DA_TOGGLE_NO_LEVELING', 1)")
    check(game.ev("DeployablesAnywhere.isNoLeveling") is True, "POS-001 the key switches it on")
    check(game.ev("DeployablesAnywhere.isNoLevelingFor(b)") is True, "POS-001 it applies to the placeable brush")
    check(game.ev("DeployablesAnywhere.isNoLevelingFor(newBrush(ConstructionBrushHusbandry))") is True,
          "POS-001 and to its subclasses (husbandry)")
    for cls in ("ConstructionBrushNewFence", "ConstructionBrushFence", "ConstructionBrushTree"):
        check(game.ev(f"DeployablesAnywhere.isNoLevelingFor(newBrush({cls}))") is False,
              f"POS-001 not to {cls}")
    game.run("press('DA_TOGGLE_NO_LEVELING', 1)")
    check(game.ev("DeployablesAnywhere.isNoLeveling") is False, "POS-001 the key switches it off again")


@test
def when_an_item_is_placed_without_leveling():
    game = placeable_game()
    skipping = "DeployablesAnywhere.isSkippingLevelingFor"
    check(game.ev(f"{skipping}(b)") is False, "POS-002 off and no height offset: leveled")
    game.run("DeployablesAnywhere.adjust.y = 0.05")
    check(game.ev(f"{skipping}(b)") is True, "POS-002 a height offset: placed without leveling")
    check(game.ev(f"{skipping}(newBrush(ConstructionBrushNewFence))") is False,
          "POS-002 a height offset counts for placeable brushes only")
    game.run("DeployablesAnywhere.adjust.y = 0; DeployablesAnywhere.setNoLeveling(true)")
    check(game.ev(f"{skipping}(b)") is True, "POS-002 placing without flattening on: placed without leveling")
    check(game.ev(f"{skipping}(newBrush(ConstructionBrushTree))") is False, "POS-002 not for a tree brush")


@test
def no_leveling_cost_update_click_and_note():
    game = placeable_game()
    check(game.ev("b:getDisplacementCost()") == (250, "costExtra"), "POS-003 leveled: the game's leveling cost")
    game.run("press('DA_TOGGLE_NO_LEVELING', 1)")
    check(game.ev("select('#', b:getDisplacementCost())") == 1 and game.ev("b:getDisplacementCost()") == 0,
          "POS-003 without leveling: the leveling cost is 0")
    game.run("b.displacementError = 17; b:updatePlaceablePosition()")
    check(game.ev("b.updateSawLevelingError") is False and game.ev("b.displacementError") == 17,
          "POS-003 the leveling error is hidden during the position update and put back")
    check(game.ev("b.cursor.message") == "$0 (no flattening)", "POS-003 the cursor shows the note no flattening")
    game.run("b.displacementError = nil; g_time = 2000")
    check(game.ev("b:onButtonPrimary()") == ("clicked", "clickExtra"), "POS-003 the click's results pass back")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") == 12000,
          "POS-003 a click arms buy without leveling for 10,000 ms, also without a leveling error")
    game.run("b.displacementError = 17; b:onButtonPrimary()")
    check(game.ev("b.clickSawLevelingError") is False and game.ev("b.displacementError") == 17,
          "POS-003 the leveling error is hidden during the click and put back")
    game = placeable_game()
    game.run("DeployablesAnywhere.adjust.y = -0.05")
    check(game.ev("b:getDisplacementCost()") == 0, "POS-003 a height offset also makes the leveling cost 0")


@test
def armed_purchase_is_bought_without_leveling():
    for method, field in (("writeStream", "written"), ("buy", "bought")):
        game = placeable_game()
        game.run("DeployablesAnywhere.setNoLeveling(true); g_time = 1000; b:onButtonPrimary(); d = newBuyData()")
        game.run("g_time = 11000")
        game.run(f"d:{method}(1, {{}})")
        check(game.ev(f"d.{field}") is False,
              f"POS-004 {method}: within 10,000 ms modifyTerrain is false before the game's own function runs")
        check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None, f"POS-004 {method}: the arm is used up")
        game.run(f"d2 = newBuyData(); d2:{method}(1, {{}})")
        check(game.ev(f"d2.{field}") is True, f"POS-004 {method}: the next purchase is unchanged")
        game.run(f"b:onButtonPrimary(); g_time = g_time + 10001; d3 = newBuyData(); d3:{method}(1, {{}})")
        check(game.ev(f"d3.{field}") is True, f"POS-004 {method}: too late, modifyTerrain stays as it was")
        check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None, f"POS-004 {method}: a late purchase uses it up")
    game = new_game()
    game.run("d = newBuyData(); d:buy()")
    check(game.ev("d.bought") is True, "POS-004 nothing armed: the purchase is unchanged")


@test
def failed_click_takes_the_arm_back():
    game = placeable_game()
    game.run("DeployablesAnywhere.setNoLeveling(true); b.failClick = true")
    ok, err = game.ev("pcall(function() return b:onButtonPrimary() end)")
    check(ok is False and err == "game click failed", "POS-005 the game's error goes on unchanged")
    game.run("DeployablesAnywhere:update(16)")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None, "POS-005 after a failed click nothing stays armed")
    game.run("b.failClick = false; b:onButtonPrimary(); DeployablesAnywhere:update(16)")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") is not None, "POS-005 a successful click stays armed")


@test
def nudge_steps_follow_the_camera():
    game = placeable_game()
    game.run("CAMERA.dir = {0, 0, -1}; press('DA_AXIS_NUDGE_FORWARD', 1)")
    a = adjust(game)
    check(near(a["x"], 0) and near(a["z"], -0.1), f"POS-010 one step away from the camera is 0.1 m along its view: {a}")
    game.run("g_time = g_time + 1000; press('DA_AXIS_NUDGE_SIDE', 1)")
    a = adjust(game)
    check(near(a["x"], 0.1) and near(a["z"], -0.1), f"POS-010 one step right is 0.1 m to the right: {a}")
    game.run("g_time = g_time + 1000; press('DA_AXIS_NUDGE_SIDE', -1); g_time = g_time + 1000; "
             "press('DA_AXIS_NUDGE_FORWARD', -1)")
    a = adjust(game)
    check(near(a["x"], 0) and near(a["z"], 0), f"POS-010 left and toward the camera go back: {a}")
    check(game.ev("DeployablesAnywhere.NUDGE_STEP") == 0.1, "POS-010 the step is 0.1 m")
    game.run("CAMERA.dir = {3, -9, 4}; g_time = g_time + 1000; press('DA_AXIS_NUDGE_FORWARD', 1)")
    a = adjust(game)
    check(near(a["x"], 0.06) and near(a["z"], 0.08), f"POS-010 a step along a diagonal view has length 0.1: {a}")


@test
def camera_ground_directions():
    game = new_game()

    def dirs(view, up=(0, 1, 0)):
        game.run(f"CAMERA.dir = {{{view[0]}, {view[1]}, {view[2]}}}; CAMERA.up = {{{up[0]}, {up[1]}, {up[2]}}}")
        return game.ev("DeployablesAnywhere.getCameraGroundDirections()")

    fx, fz, rx, rz = dirs((3, -2, 4))
    check(near(fx, 0.6) and near(fz, 0.8), "POS-011 away is the view direction flat on the ground, length 1")
    check(near(rx, -0.8) and near(rz, 0.6), "POS-011 right is (-forward z, forward x)")
    fx, fz, rx, rz = dirs((0.06, -1, 0.08), up=(0, 0, -5))
    check(near(fx, 0.6) and near(fz, 0.8),
          "POS-011 a flat squared length of exactly 0.01 (0.06, 0.08) still uses the view direction")
    fx, fz, rx, rz = dirs((0.05, -1, 0.05), up=(0, 0, -5))
    check(near(fx, 0) and near(fz, -1) and near(rx, 1) and near(rz, 0),
          "POS-011 looking almost straight down, the camera's up direction is used")
    fx, fz, rx, rz = dirs((0, -1, 0), up=(0.00005, 1, 0))
    check((fx, fz, rx, rz) == (0, -1, 1, 0), "POS-011 no ground part at all: away is world -Z, right is world +X")
    fx, fz, rx, rz = dirs((0, -1, 0), up=(0.0002, 1, 0))
    check(near(fx, 1) and near(fz, 0), "POS-011 an up direction with a ground part of 0.0002 is used")


@test
def first_nudge_locks_the_item():
    game = placeable_game()
    game.run("b.cursor.x, b.cursor.y, b.cursor.z = 10, 2, 30; CAMERA.dir = {0, 0, -1}; press('DA_AXIS_NUDGE_SIDE', 1)")
    check(game.ev("DeployablesAnywhere.adjust.lock.x") == 10 and game.ev("DeployablesAnywhere.adjust.lock.y") == 2
          and game.ev("DeployablesAnywhere.adjust.lock.z") == 30, "POS-012 the first nudge locks at the cursor position")
    game.run("b.cursor.x = 99; g_time = g_time + 1000; press('DA_AXIS_NUDGE_SIDE', 1)")
    check(game.ev("DeployablesAnywhere.adjust.lock.x") == 10, "POS-012 later nudges keep the first lock")
    res = game.ev("b:getSnappedPosition(55, 66, 77)")
    check(game.ev("b.snapIn[1]") == 10 and game.ev("b.snapIn[2]") == 42 and game.ev("b.snapIn[3]") == 30,
          "POS-012 locked: the game's snap gets the locked x and z at the terrain height")
    call = game.ev("terrainCalls[#terrainCalls]")
    check(call.node == 5 and near(call.x, 10.2) and near(call.z, 30) and call.y == 0,
          "POS-012 the terrain height of the nudged spot (locked position plus offset)")
    check(near(res[0], 10.2) and near(res[1], 42) and near(res[2], 30) and res[3] == "snapExtra",
          f"POS-013 the offsets are added to the snapped position: {res}")
    game.run("g_terrainNode = nil")
    game.ev("b:getSnappedPosition(55, 66, 77)")
    check(game.ev("b.snapIn[2]") == 2, "POS-012 without a terrain the locked height is used")
    game.run("b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (locked)", "POS-012 the cursor shows the note locked")
    game = placeable_game()
    game.run("b.cursor.x = nil; press('DA_AXIS_NUDGE_FORWARD', 1)")
    check(game.ev("DeployablesAnywhere.adjust.lock") is None, "POS-012 a cursor without a position doesn't lock")
    check(near(game.ev("DeployablesAnywhere.adjust.z"), -0.1), "(setup) the nudge itself still counts")


@test
def offsets_added_to_the_snap():
    game = placeable_game()
    game.run("DeployablesAnywhere.adjust.x = 0.1; DeployablesAnywhere.adjust.y = 0.05; DeployablesAnywhere.adjust.z = -0.2")
    res = game.ev("b:getSnappedPosition(10, 20, 30)")
    check(game.lua_list("b.snapIn") == [10, 20, 30], "POS-013 not locked: the game's snap gets the cursor position")
    check(near(res[0], 10.1) and near(res[1], 20.05) and near(res[2], 29.8) and res[3] == "snapExtra",
          f"POS-013 nudge offsets on x and z, height on y, other results unchanged: {res}")


@test
def height_steps():
    game = placeable_game()
    game.run("press('DA_AXIS_HEIGHT', 1)")
    check(near(game.ev("DeployablesAnywhere.adjust.y"), 0.05), "POS-020 one step raises 0.05 m")
    game.run("b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (no flattening, height +0.05 m)",
          f"POS-020 the cursor shows the height with sign and two decimals: {game.ev('b.cursor.message')}")
    check(game.ev("DeployablesAnywhere.HEIGHT_STEP") == 0.05, "POS-020 the step is 0.05 m")
    game.run("for i = 1, 2 do g_time = g_time + 1000; press('DA_AXIS_HEIGHT', 1) end; "
             "for i = 1, 3 do g_time = g_time + 1000; press('DA_AXIS_HEIGHT', -1) end")
    check(game.ev("DeployablesAnywhere.adjust.y") == 0,
          "POS-020 an offset within 0.001 m of zero (rounding of 3 up and 3 down) counts as exactly zero")
    game.run("b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0", "POS-020 a zero offset shows no height note")
    game.run("for i = 1, 2 do g_time = g_time + 1000; press('DA_AXIS_HEIGHT', -1) end; b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (no flattening, height -0.10 m)", "POS-020 lowering shows a minus sign")
    game.run("for i = 1, 200 do g_time = g_time + 1000; press('DA_AXIS_HEIGHT', 1) end")
    check(near(game.ev("DeployablesAnywhere.adjust.y"), 9.9), "POS-020 no limit")
    game.run("DeployablesAnywhere.adjust.y = 0.0009; press('DA_AXIS_HEIGHT', 0)")
    check(game.ev("DeployablesAnywhere.adjust.y") == 0, "POS-020 0.0009 m counts as zero")
    game.run("DeployablesAnywhere.adjust.y = 0.0011; press('DA_AXIS_HEIGHT', 0)")
    check(near(game.ev("DeployablesAnywhere.adjust.y"), 0.0011), "POS-020 0.0011 m stays")


@test
def rotation_steps():
    game = placeable_game()
    game.run("press('DA_AXIS_ROTATE', 1)")
    check(near(game.ev("DeployablesAnywhere.adjust.rotY"), math.radians(1)), "POS-030 one step is 1 degree")
    res = game.ev("b:getSnappedRotation(0.5)")
    check(near(res[0], 0.5 + math.radians(1)) and res[1] == "rotExtra",
          "POS-030 added to the first result of the snapped rotation, the others unchanged")
    game.run("b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (rotation +1°)", "POS-030 the cursor shows rotation +1°")
    game.run("for i = 1, 3 do g_time = g_time + 1000; press('DA_AXIS_ROTATE', -1) end; b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (rotation -2°)", "POS-030 the other way, with a minus sign")
    game.run("b.rotationResult = 'none'")
    check(game.ev("b:getSnappedRotation(0.5)") == ("none", "rotExtra"), "POS-030 a result that isn't a number passes")
    game.run("DeployablesAnywhere.adjust.rotY = math.rad(0.49); b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0", "POS-030 under half a degree rounds to 0: no note")
    game.run("DeployablesAnywhere.adjust.rotY = math.rad(0.51); b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (rotation +1°)", "POS-030 half a degree and more rounds to 1")


@test
def held_key_repeats():
    game = new_game()
    steps = game.ev("function(t, v) g_time = t return DeployablesAnywhere.getAxisSteps('A', v) end")
    seq = [(1000, 1, 1), (1100, 1, 0), (1250, 1, 0), (1349, 1, 0), (1350, 1, 1), (1399, 1, 0), (1400, 1, 1),
           (1450, 1, 1), (1499, 1, 0), (1500, 1, 1)]
    for t, v, want in seq:
        got = steps(t, v)
        check(got == want, f"POS-040 at {t} ms a held key gives {want}, got {got} (press, 350 ms, then every 50 ms)")
    check(steps(1651, 1) == 1, "POS-040 a gap of more than 150 ms is a new press")
    check(steps(1801, 1) == 0, "POS-040 a gap of exactly 150 ms is still held")
    check(steps(1802, 0) == 0 and steps(1803, 1) == 1, "POS-040 an input of 0 ends the hold")
    check(steps(5000, -0.3) == -1, "POS-040 the step goes the way of the input's sign")
    check(steps(5001, None) == 0 and steps(5002, -1) == -1, "POS-040 no input ends the hold too")
    game.ev("DeployablesAnywhere.getAxisSteps('B', 1)")
    check(steps(5003, -1) == 0, "POS-040 each key is held on its own (A still held)")
    check(game.ev("DeployablesAnywhere.REPEAT_DELAY") == 350 and game.ev("DeployablesAnywhere.REPEAT_INTERVAL") == 50
          and game.ev("DeployablesAnywhere.RELEASE_GAP") == 150, "POS-040 350 ms, 50 ms, 150 ms")


@test
def reset_key():
    game = placeable_game()
    game.run("CAMERA.dir = {0, 0, -1}; press('DA_AXIS_NUDGE_FORWARD', 1); press('DA_AXIS_HEIGHT', 1); "
             "press('DA_AXIS_ROTATE', 1); press('DA_RESET_ADJUST', 1)")
    check(adjust(game) == {"x": 0, "y": 0, "z": 0, "rotY": 0}, "POS-050 reset sets nudge, height and rotation to zero")
    check(game.ev("DeployablesAnywhere.adjust.lock") is None, "POS-050 reset unlocks the item")
    check(game.ev("next(DeployablesAnywhere.axisStates)") is None, "POS-050 reset ends every held key")
    game.run("press('DA_AXIS_HEIGHT', 1)")
    check(near(game.ev("DeployablesAnywhere.adjust.y"), 0.05), "POS-050 a key held across a reset gives a fresh step")


@test
def reset_on_new_item_keeps_modes():
    game = placeable_game()
    game.run("DeployablesAnywhere.setEnabled(true); DeployablesAnywhere.setNoLeveling(true); "
             "press('DA_AXIS_NUDGE_FORWARD', 1); press('DA_AXIS_ROTATE', 1); b2 = newBrush(ConstructionBrushPlaceable); "
             "b2:activate()")
    check(adjust(game) == {"x": 0, "y": 0, "z": 0, "rotY": 0} and game.ev("DeployablesAnywhere.adjust.lock") is None
          and game.ev("next(DeployablesAnywhere.axisStates)") is None,
          "POS-051 activating a placeable brush resets the fine adjustment")
    check(game.ev("b2.activated") == 1, "POS-051 the game's activate still runs")
    check(game.ev("DeployablesAnywhere.isEnabled") is True and game.ev("DeployablesAnywhere.isNoLeveling") is True,
          "POS-051 free placement and placing without flattening stay on")
    game.run("press('DA_AXIS_HEIGHT', 1); screen:onClose()")
    check(game.ev("DeployablesAnywhere.adjust.y") == 0, "POS-051 leaving construction mode resets too")


@test
def other_brushes_get_no_offsets():
    game = new_game()
    game.run("DeployablesAnywhere.adjust = {x = 1, y = 2, z = 3, rotY = 0.5, lock = {x = 7, y = 8, z = 9}}; "
             "o = newBrush(ConstructionBrushPlaceable, {isa = function() return false end})")
    check(game.ev("o:getSnappedPosition(10, 20, 30)") == (10, 20, 30, "snapExtra"),
          "POS-052 a brush that isn't a placeable brush gets no offsets or lock")
    check(game.ev("o:getSnappedRotation(0.25)") == (0.25, "rotExtra"), "POS-052 and no rotation offset")
    check(game.lua_list("DeployablesAnywhere.getCursorNotes(newBrush(ConstructionBrushNewFence))") == [],
          "POS-052 no locked, height or rotation notes for other brushes")
    game.run("b = newBrush(ConstructionBrushPlaceable)")
    check(game.ev("select('#', b:getSnappedPosition())") == 4 and game.ev("b.snapIn[1]") is None
          and game.ev("b:getSnappedPosition()") == (None, None, None, "snapExtra"),
          "POS-052 a snap without a position is the game's, unchanged (no lock applied)")


@test
def husbandry_brush_gets_the_offsets_once():
    game = new_game()
    game.run("h = newBrush(ConstructionBrushHusbandry); DeployablesAnywhere.adjust.x = 0.1; "
             "DeployablesAnywhere.adjust.rotY = math.rad(1)")
    res = game.ev("h:getSnappedPosition(10, 20, 30)")
    check(near(res[0], 10.1), f"POS-053 the husbandry brush's own snap adds the offset once: {res}")
    check(near(game.ev("h:getSnappedRotation(0)")[0], math.radians(1)), "POS-053 it inherits the rotation offset")
    game.run("DeployablesAnywhere.setNoLeveling(true)")
    check(game.ev("h:getDisplacementCost()") == 0, "POS-053 and placing without flattening")


@test
def nudge_without_screen_brush_or_cursor():
    for why, setup in (("no construction screen", "g_constructionScreen = nil"),
                       ("no brush on the screen", "g_constructionScreen.brush = nil"),
                       ("a brush without a cursor", "b.cursor = nil")):
        game = placeable_game()
        game.run(f"CAMERA.dir = {{0, 0, -1}}; {setup}; press('DA_AXIS_NUDGE_FORWARD', 1)")
        check(game.ev("DeployablesAnywhere.adjust.lock") is None, f"POS-014 {why}: the nudge locks nothing")
        check(near(game.ev("DeployablesAnywhere.adjust.z"), -0.1), f"POS-014 {why}: the offset still changes by the step")
