"""Free placement (docs/specs/free-placement.md, FREE): which checks are skipped, placeables, fences, the cursor."""
from harness import check, new_game, test

# Error codes of the stubs (tests/harness.py): ConstructionBrush 1 LAND_NOT_OWNED, 2 NO_PERMISSION, 3 RESTRICTED_AREA,
# 4 STORE_PLACE, 5 SPAWN_PLACE; ConstructionBrushPlaceable 10 PLACEABLE_COLLISION, 11 NOT_ENOUGH_MONEY,
# 12 NOT_ENOUGH_SLOTS, 13 CANNOT_BE_BOUGHT, 14 IN_WATER, 15 LIMIT_REACHED, 16 CANNOT_BE_PLACED_AT,
# 17 DISPLACEMENT_NOT_POSSIBLE, 18 DENSITY_HEIGHT, 40 SLOT_FULL (40 is AREA_BLOCKED in ConstructionBrush);
# ConstructionBrushNewFence 20 FENCE_ANGLE, 21 FENCE_NO_PERMISSION.


def placeable_game(fields="", free=True):
    game = new_game()
    game.run(f"p = newPlaceable({{{fields}}}); b = newBrush(ConstructionBrushPlaceable, {{placeable = p}}); "
             f"screen = selectBrush(b)")
    if free:
        game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    return game


@test
def free_placement_toggles_with_its_key():
    game = new_game()
    check(game.ev("DeployablesAnywhere.isEnabled") is False, "FREE-001 free placement is off when the mod loads")
    game.run("b = newBrush(ConstructionBrushPlaceable); screen = selectBrush(b); press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("DeployablesAnywhere.isEnabled") is True, "FREE-001 the key switches free placement on")
    game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("DeployablesAnywhere.isEnabled") is False, "FREE-001 the key switches it off again")


@test
def free_placement_goes_off_on_close_and_unload():
    game = new_game()
    game.run("b = newBrush(ConstructionBrushPlaceable); screen = selectBrush(b); press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    game.run("screen:onClose()")
    check(game.ev("DeployablesAnywhere.isEnabled") is False, "FREE-002 leaving construction mode switches it off")
    game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("DeployablesAnywhere.isEnabled") is True, "(setup) on again")
    game.run("DeployablesAnywhere:deleteMap()")
    check(game.ev("DeployablesAnywhere.isEnabled") is False, "FREE-002 unloading the map switches it off")


@test
def placing_brushes_are_recognized():
    game = new_game()
    is_placing = game.ev("DeployablesAnywhere.isPlacingBrush")
    for cls in ("ConstructionBrushPlaceable", "ConstructionBrushNewFence", "ConstructionBrushFence",
                "ConstructionBrushTree", "ConstructionBrushHusbandry"):
        check(game.ev(f"DeployablesAnywhere.isPlacingBrush(newBrush({cls}))") is True,
              f"FREE-003 a {cls} counts as a placing brush")
    game.run("Deeper = {}; Class(Deeper, ConstructionBrushHusbandry)")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(Deeper))") is True,
          "FREE-003 a subclass of a subclass counts (the whole metatable chain)")
    for cls in ("ConstructionBrushLandscaping", "ConstructionBrushDestruct", "ConstructionBrush"):
        check(game.ev(f"DeployablesAnywhere.isPlacingBrush(newBrush({cls}))") is False,
              f"FREE-003 a {cls} is left alone")
    check(is_placing("brush") is False and is_placing(None) is False and is_placing(5) is False,
          "FREE-003 anything that isn't a table is left alone")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(ConstructionBrushLandscaping, "
                  "{isa = function(self, c) return c == ConstructionBrushTree end}))") is True,
          "FREE-003 a brush whose isa says it is a tree brush counts")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(ConstructionBrushPlaceable, "
                  "{isa = function() return false end}))") is False,
          "FREE-003 isa wins over the metatable chain")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(ConstructionBrushLandscaping, "
                  "{isa = function() return 1 end}))") is False,
          "FREE-003 isa must say true, not just something")
    check(game.ev("DeployablesAnywhere.isPlacingBrush({})") is False, "FREE-003 a table without class is left alone")


@test
def missing_brush_classes_are_skipped():
    game = new_game(setup="ConstructionBrushTree = nil; ConstructionBrushFence = nil")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(ConstructionBrushNewFence))") is True,
          "FREE-004 the classes the game has still count")
    check(game.ev("DeployablesAnywhere.isPlacingBrush(newBrush(ConstructionBrushLandscaping))") is False,
          "FREE-004 a missing class matches nothing, without an error")
    check(game.ev("DeployablesAnywhere.isInstanceOf({}, nil)") is False, "FREE-004 a nil class matches nothing")


@test
def which_error_codes_are_skipped():
    game = new_game()
    skip = game.ev("DeployablesAnywhere.isBypassableError")
    for code, name in [(1, "LAND_NOT_OWNED"), (3, "RESTRICTED_AREA"), (4, "STORE_PLACE"), (5, "SPAWN_PLACE"),
                       (10, "PLACEABLE_COLLISION"), (14, "IN_WATER"), (16, "CANNOT_BE_PLACED_AT"),
                       (17, "DISPLACEMENT_NOT_POSSIBLE"), (18, "DENSITY_HEIGHT"), (20, "FENCE_ANGLE")]:
        check(skip(code) is True, f"FREE-010 {name} ({code}) is skipped")
    for code, name in [(2, "NO_PERMISSION"), (11, "NOT_ENOUGH_MONEY"), (12, "NOT_ENOUGH_SLOTS"),
                       (13, "CANNOT_BE_BOUGHT"), (15, "LIMIT_REACHED"), (21, "FENCE_NO_PERMISSION")]:
        check(skip(code) is False, f"FREE-010 {name} ({code}) stays enforced")
    check(skip(99) is False and skip(None) is False, "FREE-010 a code without a name, and no code, stay")
    check(skip(40) is False, "FREE-010 ConstructionBrushPlaceable's name (SLOT_FULL) wins over ConstructionBrush's")
    game.run("ConstructionBrushNewFence.ERROR.FENCE_PERMISSION_X = 50; ConstructionBrush.ERROR.OPEN_X = 50")
    check(skip(50) is False, "FREE-010 ConstructionBrushNewFence's name wins over ConstructionBrush's")
    game.run("ConstructionBrushNewFence.ERROR.FENCE_MONEY_X = 10")
    check(skip(10) is True, "FREE-010 ConstructionBrushPlaceable's name wins over ConstructionBrushNewFence's")
    game.run("ConstructionBrush.ERROR.OPEN_Y = 60")
    check(skip(60) is True, "FREE-010 a name found only in ConstructionBrush counts")
    game.run("ConstructionBrush.ERROR.A_PERMISSIONS = 61; ConstructionBrush.ERROR.ABOUGHTX = 62")
    check(skip(61) is False and skip(62) is False, "FREE-010 the kept words may stand anywhere in the name")


@test
def access_check_skips_location_errors():
    game = new_game()
    game.run("b = newBrush(ConstructionBrushPlaceable, {accessError = 1, accessExtra = 'x'}); screen = selectBrush(b)")
    check(game.ev("{b:verifyAccess(1, 2, 3)}")[1] == 1 and game.ev("select(2, b:verifyAccess(1, 2, 3))") == "x",
          "FREE-011 with free placement off the access error comes back unchanged")
    game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("select('#', b:verifyAccess(1, 2, 3))") == 1 and game.ev("b:verifyAccess(1, 2, 3)") is None,
          "FREE-011 with free placement on a skipped error becomes no error")
    game.run("b.accessError = 2")
    check(game.ev("b:verifyAccess(1, 2, 3)") == (2, "x"), "FREE-011 a kept error comes back with all its values")
    game.run("b.accessError = nil")
    check(game.ev("select('#', b:verifyAccess(1, 2, 3))") == 2 and game.ev("select(2, b:verifyAccess(1, 2, 3))") == "x",
          "FREE-011 no error comes back with all its values")
    game.run("t = newBrush(ConstructionBrushTree, {accessError = 1})")
    check(game.ev("t:verifyAccess(1, 2, 3)") is None, "FREE-011 the tree brush's own access check is hooked too")
    game.run("l = newBrush(ConstructionBrushLandscaping, {accessError = 1, accessExtra = 'y'})")
    check(game.ev("l:verifyAccess(1, 2, 3)") == (1, "y"), "FREE-011 other brushes keep their access errors")


@test
def probe_run_returns_no_error_unchanged():
    game = placeable_game()
    game.run("b.daSkippedReason = 'old'")
    check(game.ev("select('#', b:verifyPlacement(1, 2, 3, 0))") == 2, "FREE-020 nothing fails: both values of the unchanged run come back")
    game.run("b.verifyRuns = 0; b.daSkippedReason = 'old'")
    check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == (None, "noError"),
          "FREE-020 nothing fails: the unchanged run's result is returned as it is")
    check(game.ev("b.verifyRuns") == 1, "FREE-020 nothing fails: the check runs once")
    check(game.ev("b.daSkippedReason") is None, "FREE-020 no skipped check is remembered")
    game.run("g_currentMission.money = 10; b.price = 500; b.verifyRuns = 0; b.daSkippedReason = 'old'")
    check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == 11, "FREE-020 a kept error of the unchanged run is the result")
    check(game.ev("b.verifyRuns") == 1 and game.ev("b.daSkippedReason") is None,
          "FREE-020 a kept error: one run, nothing remembered")


@test
def probe_run_does_not_skip_access_errors():
    game = placeable_game()
    game.run("b.accessError = 1")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.verifyRuns") == 2,
          "FREE-020 the access check skips nothing in the unchanged run, so its error leads to a second run")
    check(game.ev("b.daSkippedReason") == "Land is not owned by you",
          "FREE-020 the access error of the unchanged run is what is remembered")
    check(game.ev("DeployablesAnywhere.isProbing") is False, "FREE-020 probing ends after the run")


@test
def skipped_reason_order():
    game = placeable_game("cannotPlaceAt = true")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "Own check says no", "FREE-021 the check's own message comes first")
    game = placeable_game("overlap = true")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "Collides with another object",
          "FREE-021 else the game's text for the code through g_i18n")
    game = placeable_game("inWater = true")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "IN_WATER", "FREE-021 else the code's name")
    game = placeable_game("overlap = true")
    game.run("ConstructionBrush.ERROR_MESSAGES[10] = 'warning_restrictedArea'; "
             "ConstructionBrushNewFence.ERROR_MESSAGES = {[10] = 'warning_areaBlocked'}")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "Collides with another object",
          "FREE-021 ConstructionBrushPlaceable's text comes first")
    game = placeable_game("inWater = true")
    game.run("ConstructionBrush.ERROR_MESSAGES[14] = 'warning_restrictedArea'; "
             "ConstructionBrushNewFence.ERROR_MESSAGES = {[14] = 'warning_areaBlocked'}")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "Area text", "FREE-021 then ConstructionBrushNewFence's, then ConstructionBrush's")
    game = placeable_game()
    game.run("b.accessError = 3; b.accessExtra = 'Access says'")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.daSkippedReason") == "Access says", "FREE-021 the second value of the access check's result")


@test
def second_run_replaces_the_location_checks():
    game = placeable_game("cannotPlaceAt = true, notOwned = true, areaNotOwned = true, inWater = true, overlap = true, "
                          "zones = true, places = true, blocked = true, density = true")
    result = game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(result == (None, "noError"), f"FREE-023 the second run's no-error result is returned as it is: {result}")
    check(game.ev("b.verifyRuns") == 2, "FREE-022 the check runs a second time")
    run1, run2 = "b.seenPerRun[1]", "b.seenPerRun[2]"
    check(game.ev(f"{run1}.getIsOnOwnedFarmland[1]") is False and game.ev(f"{run1}.getHasOverlap[1]") is True,
          "FREE-020 the first run sees the placeable's own checks")
    expect = {"getCanBePlacedAt": True, "getIsOnOwnedFarmland": True, "getIsAreaOwnedByFarm": True,
              "getCanBePlacedInWater": True, "getHasOverlap": False, "getHasOverlapWithZones": False,
              "getHasOverlapWithPlaces": False, "getIsAreaBlocked": False, "getHasOverlapWithDensityHeight": False}
    for name, value in expect.items():
        check(game.ev(f"{run2}.{name}[1]") is value, f"FREE-022 in the second run {name} answers {value}")
    check(game.ev(f"#{run2}.getCanBePlacedAt") == 1 and game.ev(f"select('#', unpack({run2}.getCanBePlacedAt))") == 1,
          "FREE-022 getCanBePlacedAt answers true, nil (no message)")
    for name in expect:
        check(game.ev(f"rawget(p, '{name}')") is None,
              f"FREE-022 afterwards {name} is the class's again, not left behind as a field")
    check(game.ev("p:getIsOnOwnedFarmland()") is False, "FREE-022 afterwards the placeable's own check works again")


@test
def second_run_puts_own_functions_back_and_skips_missing_ones():
    game = placeable_game("notOwned = true")
    game.run("own = function() return false end; rawset(p, 'getIsOnOwnedFarmland', own)")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.ev("b.seenPerRun[2].getIsOnOwnedFarmland[1]") is True, "FREE-022 an own function is replaced too")
    check(game.ev("rawget(p, 'getIsOnOwnedFarmland') == own"), "FREE-022 an own function is put back")
    game = new_game()
    game.run("p = {getIsOnOwnedFarmland = function() return false end}; "
             "b = newBrush(ConstructionBrushPlaceable, {placeable = p}); screen = selectBrush(b); "
             "press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    game.ev("b:verifyPlacement(1, 2, 3, 0)")
    check(game.lua_list("keys(b.seenPerRun[2])") == ["getIsOnOwnedFarmland"],
          "FREE-022 only the functions the placeable has are replaced")
    check(game.lua_list("keys(p)") == ["getIsOnOwnedFarmland"], "FREE-022 afterwards it has exactly its own fields")


@test
def second_run_without_preview_placeable():
    for value in ("nil", "'not a table'"):
        game = new_game()
        game.run(f"b = newBrush(ConstructionBrushPlaceable, {{placeable = {value}, accessError = 1}}); "
                 "screen = selectBrush(b); press('DA_TOGGLE_FREE_PLACEMENT', 1)")
        check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == (None, "noError"),
              f"FREE-022 without a preview placeable ({value}) the check runs again and the access error is skipped")
        check(game.ev("b.verifyRuns") == 2, "FREE-022 without a preview placeable the check runs a second time")


@test
def still_skipped_error_checks_money_and_slots():
    game = placeable_game("notOwned = true")
    game.run("b.extraErrors = {[2] = 3}; b.price = 500; function vp() b.verifyRuns = 0 return b:verifyPlacement(1, 2, 3, 0) end")
    check(game.ev("select('#', vp())") == 1 and game.ev("vp()") is None,
          "FREE-023 a still skipped error with money and a slot: no error")
    game.run("g_currentMission.money = 499")
    check(game.ev("vp()") == 11, "FREE-023 less money than the price: NOT_ENOUGH_MONEY")
    game.run("g_currentMission.money = 500")
    check(game.ev("vp()") is None, "FREE-023 exactly the price is enough")
    game.run("b.storeItem = {name = 'shed'}; g_currentMission.slotSystem.free = false")
    check(game.ev("vp()") == 12, "FREE-023 no free slot: NOT_ENOUGH_SLOTS")
    check(game.ev("g_currentMission.slotSystem.askedFor == b.storeItem"), "FREE-023 the slots of the brush's store item")
    game.run("g_currentMission.money = 0")
    check(game.ev("vp()") == 11, "FREE-023 money is checked before slots")
    game.run("g_currentMission.money = 1000; b.storeItem = nil")
    check(game.ev("vp()") is None, "FREE-023 without a store item no slot check")
    game.run("b.storeItem = {}; g_currentMission.slotSystem = nil")
    check(game.ev("vp()") is None, "FREE-023 without a slot system no slot check")
    game.run("g_currentMission.money = 0; rawset(b, 'getPrice', 500)")
    check(game.ev("vp()") is None, "FREE-023 without a getPrice function no money check")


@test
def second_run_kept_error_is_the_result():
    game = placeable_game("notOwned = true")
    game.run("b.extraErrors = {[2] = 13}; b.extraMessage = 'not for sale'")
    check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == (13, "not for sale"),
          "FREE-023 a kept error of the second run is the result, with its values")


@test
def free_placement_off_leaves_the_check_alone():
    game = placeable_game("notOwned = true", free=False)
    check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == 1, "FREE-024 free placement off: the game's error")
    check(game.ev("b.verifyRuns") == 1, "FREE-024 free placement off: one run")
    game = new_game()
    game.run("p = newPlaceable({notOwned = true}); "
             "b = newBrush(ConstructionBrushPlaceable, {placeable = p, isa = function() return false end}); "
             "DeployablesAnywhere.setEnabled(true)")
    check(game.ev("b:verifyPlacement(1, 2, 3, 0)") == 1 and game.ev("b.verifyRuns") == 1,
          "FREE-024 a brush that isn't a placing brush: the game's check, once")


@test
def leveling_error_hidden_during_update():
    game = placeable_game()
    game.run("b.displacementError = 17")
    check(game.ev("b:updatePlaceablePosition()") == ("updated", "updateExtra"), "FREE-030 the update's results pass back")
    check(game.ev("b.updateSawLevelingError") is False, "FREE-030 the update doesn't see the leveling error")
    check(game.ev("b.displacementError") == 17, "FREE-030 the leveling error is put back afterwards")
    game.run("b.newLevelingError = 18")
    game.ev("b:updatePlaceablePosition()")
    check(game.ev("b.displacementError") == 18, "FREE-030 a new error set by the update stays")
    game = placeable_game(free=False)
    game.run("b.displacementError = 17")
    game.ev("b:updatePlaceablePosition()")
    check(game.ev("b.updateSawLevelingError") == 17, "FREE-030 free placement off: the update sees the error")
    game = placeable_game()
    game.run("b.displacementError = 17; b.cursor = nil")
    check(game.ev("b:updatePlaceablePosition()") == ("updated", "updateExtra") and game.ev("b.updateSawLevelingError") == 17,
          "FREE-030 without a cursor: the game's update, the leveling error not hidden")


@test
def click_past_leveling_error_arms_buy_without_leveling():
    game = placeable_game()
    game.run("b.displacementError = 17; g_time = 5000")
    check(game.ev("b:onButtonPrimary()") == ("clicked", "clickExtra"), "FREE-031 the click's results pass back")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") == 15000,
          "FREE-031 buy without leveling is armed for 10,000 ms of game time")
    check(game.ev("b.clickSawLevelingError") is False, "FREE-031 the leveling error is hidden during the click")
    check(game.ev("b.displacementError") == 17, "FREE-031 and put back afterwards")
    check(game.ev("DeployablesAnywhere.SKIP_LEVELING_TIMEOUT") == 10000, "FREE-031 the timeout is 10,000 ms")


@test
def click_without_leveling_error_arms_nothing():
    game = placeable_game()
    check(game.ev("b:onButtonPrimary()") == ("clicked", "clickExtra"), "FREE-032 the click's results pass back")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None, "FREE-032 no leveling error: nothing is armed")
    check(game.ev("b.clicks") == 1, "FREE-032 the game's click runs once")


@test
def click_left_alone_without_placeable_or_mode():
    game = new_game()
    game.run("b = newBrush(ConstructionBrushPlaceable, {displacementError = 17}); screen = selectBrush(b); "
             "press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("b:onButtonPrimary()") == ("clicked", "clickExtra"), "FREE-033 no preview placeable: the game's click")
    check(game.ev("b.clickSawLevelingError") == 17 and game.ev("DeployablesAnywhere.skipLevelingUntil") is None,
          "FREE-033 no preview placeable: nothing hidden or armed")
    game = placeable_game(free=False)
    game.run("b.displacementError = 17")
    game.ev("b:onButtonPrimary()")
    check(game.ev("b.clickSawLevelingError") == 17 and game.ev("DeployablesAnywhere.skipLevelingUntil") is None,
          "FREE-033 neither free placement nor without flattening: the game's click, unchanged")


@test
def cursor_names_what_was_skipped():
    game = placeable_game("notOwned = true")
    game.run("b.price = 500; b.displacementError = 17; b:verifyPlacement(1, 2, 3, 0); b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$500 (free placement: Land is not owned by you; Terrain cannot be leveled here)",
          f"FREE-040 the skipped check and the leveling error: {game.ev('b.cursor.message')}")
    game.run("b.displacementError = 18; b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$500 (free placement: Land is not owned by you; DENSITY_HEIGHT)",
          "FREE-040 a leveling error without text is named by its code name")
    game.run("press('DA_TOGGLE_NO_LEVELING', 1); b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$500 (free placement: Land is not owned by you, no flattening)",
          f"FREE-040 placed without leveling anyway: the leveling error isn't named: {game.ev('b.cursor.message')}")
    game = placeable_game()
    game.run("b:verifyPlacement(1, 2, 3, 0); b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (free placement)", "FREE-040 nothing skipped: just (free placement)")


@test
def cursor_notes_order_and_untouched_messages():
    game = placeable_game()
    game.run("press('DA_TOGGLE_NO_LEVELING', 1); DeployablesAnywhere.adjust.lock = {x = 1, y = 2, z = 3}; "
             "DeployablesAnywhere.adjust.y = 0.1; DeployablesAnywhere.adjust.rotY = math.rad(2); "
             "b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0 (free placement, no flattening, locked, height +0.10 m, rotation +2°)",
          f"FREE-041 all notes in one pair of parentheses, in order: {game.ev('b.cursor.message')}")
    game.run("b.message = 5; b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == 5, "FREE-041 a message that isn't text is shown unchanged")
    game = placeable_game(free=False)
    game.run("b:updatePlaceablePosition()")
    check(game.ev("b.cursor.message") == "$0", "FREE-041 no notes: the message is unchanged")
    check(game.ev("b.cursor.setMessage == GuiTopDownCursor.setMessage"),
          "FREE-041 the cursor's own message function is back after the update")


def fence_game(segment="newSegment(0, 300)", errors="{'Angle too steep'}", valid="false", free=True):
    game = new_game()
    game.run(f"b = newBrush(ConstructionBrushNewFence, {{segmentErrors = {errors}, segmentValid = {valid}, "
             f"currentSegment = {segment}}}); screen = selectBrush(b)")
    if free:
        game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    return game


@test
def fence_valid_segment_passes_held_messages():
    game = fence_game(valid="true")
    check(game.ev("b:validateCurrentSegment()") == (True, "validateExtra"), "FREE-050 a valid segment: the game's result")
    check(game.ev("#b.cursor.errors") == 1 and game.ev("b.cursor.errors[1][1]") == "Angle too steep",
          "FREE-050 the held messages are passed on")
    check(game.ev("b.cursor.setErrorMessage == GuiTopDownCursor.setErrorMessage"),
          "FREE-050 the cursor's own error function is back afterwards")


@test
def fence_invalid_segment_allowed_with_money():
    game = fence_game()
    check(game.ev("select('#', b:validateCurrentSegment())") == 1, "FREE-051 an allowed segment gives one result")
    game.run("b.cursor.errors = {}")
    check(game.ev("b:validateCurrentSegment()") is True, "FREE-051 an invalid segment is allowed anyway")
    check(game.ev("b.cursor.message") == "$300 (free placement: Angle too steep)",
          f"FREE-051 the cursor shows the price and the first held message: {game.ev('b.cursor.message')}")
    check(game.ev("#b.cursor.errors") == 0, "FREE-051 the held messages aren't shown as errors")
    game = fence_game(errors="{}")
    game.ev("b:validateCurrentSegment()")
    check(game.ev("b.cursor.message") == "$300 (free placement)", "FREE-051 no held message: (free placement)")
    game = fence_game(errors="{''}")
    game.ev("b:validateCurrentSegment()")
    check(game.ev("b.cursor.message") == "$300 (free placement)", "FREE-051 an empty message is left out")
    game = fence_game(errors="{'first', 'second'}")
    game.ev("b:validateCurrentSegment()")
    check(game.ev("b.cursor.message") == "$300 (free placement: first)", "FREE-051 only the first held message")
    game = fence_game(segment="newSegment(0, nil)")
    game.run("g_currentMission.money = 0")
    check(game.ev("b:validateCurrentSegment()") is True and game.ev("b.cursor.message") == "$0 (free placement: Angle too steep)",
          "FREE-051 a segment without a price costs 0")
    game = fence_game()
    game.run("g_currentMission.money = 300")
    check(game.ev("b:validateCurrentSegment()") is True, "FREE-051 exactly the price is enough")


@test
def fence_refused_without_segment_start_or_money():
    for segment, why in [("nil", "no current segment"), ("{getStartPos = 5}", "no getStartPos function"),
                         ("newSegment(nil, 300)", "no start position")]:
        game = fence_game(segment=segment, errors="{'Angle too steep'}")
        check(game.ev("b:validateCurrentSegment()") == (False, "validateExtra"), f"FREE-052 {why}: the game's result")
        check(game.ev("#b.cursor.errors") == 1 and game.ev("b.cursor.errors[1].n") == 3
              and game.ev("b.cursor.errors[1][2]") == "second" and game.ev("b.cursor.errors[1][3]") == 3,
              f"FREE-052 {why}: the held messages reach the cursor with all their values")
        check(game.ev("b.cursor.message") is None, f"FREE-052 {why}: no price message")
    game = fence_game()
    game.run("g_currentMission.money = 299")
    check(game.ev("b:validateCurrentSegment()") == (False, "validateExtra") and game.ev("#b.cursor.errors") == 1,
          "FREE-052 less money than the price: refused with the held messages")


@test
def fence_check_unchanged_when_off_or_no_cursor():
    game = fence_game(free=False)
    check(game.ev("b:validateCurrentSegment()") == (False, "validateExtra") and game.ev("#b.cursor.errors") == 1,
          "FREE-053 free placement off: the game's segment check")
    check(game.ev("b.cursor.message") is None, "FREE-053 free placement off: no free placement message")
    game = new_game()
    game.run("b = newBrush(ConstructionBrushNewFence, {noCursor = true, currentSegment = newSegment(0, 300)}); "
             "DeployablesAnywhere.setEnabled(true)")
    check(game.ev("b:validateCurrentSegment()") == (False, "validateExtra"),
          "FREE-053 without a cursor: the game's result, not allowed")
