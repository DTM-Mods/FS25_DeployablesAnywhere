"""Mod package (docs/specs/package.md, PKG): modDesc, shipped files, installing the hooks, undo after a call,
leaving construction mode and unloading the map."""
import math
import re

from harness import MODDESC, ROOT, SCRIPTS, check, new_game, test

# The game's functions before the mod hooks them, saved by a setup that runs before the script
SAVE_ORIGINALS = """
ORIG = {
    verifyAccess = ConstructionBrush.verifyAccess, treeVerifyAccess = ConstructionBrushTree.verifyAccess,
    activate = ConstructionBrushPlaceable.activate, validate = ConstructionBrushNewFence.validateCurrentSegment,
    writeStream = BuyPlaceableData.writeStream, buy = BuyPlaceableData.buy,
    register = ConstructionScreen.registerBrushActionEvents, onClose = ConstructionScreen.onClose,
    husbandrySnap = ConstructionBrushHusbandry.getSnappedPosition,
}
for _, name in ipairs({"verifyPlacement", "updatePlaceablePosition", "onButtonPrimary", "getDisplacementCost",
    "getSnappedPosition", "getSnappedRotation"}) do
    ORIG[name] = ConstructionBrushPlaceable[name]
end
"""
PLACEABLE_FUNCTIONS = ["verifyPlacement", "updatePlaceablePosition", "onButtonPrimary", "getDisplacementCost",
                       "getSnappedPosition", "getSnappedRotation"]


@test
def moddesc_basics():
    check(MODDESC.get("descVersion") == "116", "PKG-001 descVersion 116")
    check(MODDESC.findtext("title/en") == "Deployables Anywhere", "PKG-001 the English title")
    check(MODDESC.findtext("title/de") == "Überall Platzieren", "PKG-001 the German title")
    check(MODDESC.findtext("iconFilename") == "icon_deployablesAnywhere.dds", "PKG-001 the icon")
    check(MODDESC.find("multiplayer").get("supported") == "true", "PKG-001 multiplayer is supported")
    check(MODDESC.find("l10n").get("filenamePrefix") == "translations/translation", "PKG-001 the text files")
    check(SCRIPTS == ["scripts/DeployablesAnywhere.lua"], f"PKG-001 the one script: {SCRIPTS}")


@test
def descriptions_state_the_code_numbers_and_keys():
    game = new_game()
    nudge_cm = round(game.ev("DeployablesAnywhere.NUDGE_STEP") * 100)
    height_cm = round(game.ev("DeployablesAnywhere.HEIGHT_STEP") * 100)
    degrees = round(math.degrees(game.ev("DeployablesAnywhere.ROTATION_STEP")))
    check((nudge_cm, height_cm, degrees) == (10, 5, 1), "PKG-002 (the code: 10 cm, 5 cm, 1 degree)")
    bindings = {ab.get("action"): [b.get("input").split() for b in ab] for ab in MODDESC.find("inputBinding")}
    for inputs in bindings.values():
        check(all(i[:2] == ["KEY_lctrl", "KEY_lshift"] for i in inputs), "PKG-002 (every key is Ctrl+Shift+...)")
    keys = {a: [i[2] for i in inputs] for a, inputs in bindings.items()}
    check(keys == {"DA_TOGGLE_FREE_PLACEMENT": ["KEY_p"], "DA_TOGGLE_NO_LEVELING": ["KEY_g"],
                   "DA_AXIS_NUDGE_FORWARD": ["KEY_up", "KEY_down"], "DA_AXIS_NUDGE_SIDE": ["KEY_right", "KEY_left"],
                   "DA_AXIS_HEIGHT": ["KEY_pageup", "KEY_pagedown"], "DA_AXIS_ROTATE": ["KEY_period", "KEY_comma"],
                   "DA_RESET_ADJUST": ["KEY_backspace"]}, f"PKG-002 (the keys in modDesc) {keys}")
    en = MODDESC.findtext("description/en")
    de = MODDESC.findtext("description/de")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    texts = {
        "en": (en, ["Ctrl+Shift+P", "Ctrl+Shift+G", "Ctrl+Shift+Arrow keys", "Ctrl+Shift+PageUp/PageDown",
                    "Ctrl+Shift+Comma/Period", "Ctrl+Shift+Backspace", f"nudge {nudge_cm} cm",
                    f"raise/lower {height_cm} cm", f"rotate {degrees}°"]),
        "de": (de, ["Strg+Umschalt+P", "Strg+Umschalt+G", "Strg+Umschalt+Pfeiltasten", "Strg+Umschalt+Bild auf/Bild ab",
                    "Strg+Umschalt+Komma/Punkt", "Strg+Umschalt+Rücktaste", f"{nudge_cm} cm verschieben",
                    f"{height_cm} cm höher/tiefer", f"um {degrees}° drehen"]),
        "README": (readme, ["Ctrl+Shift+P", "Ctrl+Shift+G", "Ctrl+Shift+Arrow keys", "Ctrl+Shift+PageUp / PageDown",
                            "Ctrl+Shift+Comma / Period", "Ctrl+Shift+Backspace", f"item {nudge_cm} cm away",
                            f"Raise or lower {height_cm} cm", f"Rotate {degrees}°"]),
    }
    for where, (text, needles) in texts.items():
        for needle in needles:
            check(needle in text, f"PKG-002 the {where} description says {needle!r}")


@test
def loaded_files_ship():
    for rel in SCRIPTS + ["translations/translation_en.xml", "translations/translation_de.xml",
                          MODDESC.findtext("iconFilename")]:
        check((ROOT / rel).is_file(), f"PKG-003 {rel} ships with the mod")


@test
def script_catches_no_errors():
    src = (ROOT / SCRIPTS[0]).read_text(encoding="utf-8")
    code = re.sub(r"--[^\n]*", "", src)
    check(re.search(r"\b(x?pcall)\b", code) is None, "PKG-004 the script has no pcall or xpcall")


@test
def hooks_are_installed_and_the_game_still_runs():
    game = new_game(setup=SAVE_ORIGINALS)
    check(game.ev("listeners[1] == DeployablesAnywhere") and game.ev("#listeners") == 1,
          "PKG-010 the mod's event listener is registered")
    for name in PLACEABLE_FUNCTIONS:
        check(game.ev(f"ConstructionBrushPlaceable.{name} ~= ORIG.{name}"), f"PKG-010 ConstructionBrushPlaceable.{name} is hooked")
    for expr in ("ConstructionBrush.verifyAccess ~= ORIG.verifyAccess",
                 "ConstructionBrushTree.verifyAccess ~= ORIG.treeVerifyAccess",
                 "ConstructionBrushHusbandry.getSnappedPosition ~= ORIG.husbandrySnap",
                 "ConstructionBrushPlaceable.activate ~= ORIG.activate",
                 "ConstructionBrushNewFence.validateCurrentSegment ~= ORIG.validate",
                 "BuyPlaceableData.writeStream ~= ORIG.writeStream", "BuyPlaceableData.buy ~= ORIG.buy",
                 "ConstructionScreen.registerBrushActionEvents ~= ORIG.register",
                 "ConstructionScreen.onClose ~= ORIG.onClose"):
        check(game.ev(expr), f"PKG-010 hooked: {expr}")
    check(game.ev("rawget(ConstructionBrushNewFence, 'verifyAccess')") is None,
          "PKG-010 a placing brush class without its own verifyAccess gets none")
    check(game.ev("rawget(ConstructionBrushHusbandry, 'verifyPlacement')") is None,
          "PKG-010 the husbandry brush gets only the functions it defines itself")
    # The game's own functions still run
    game.run("b = newBrush(ConstructionBrushPlaceable); b:activate(); screen = selectBrush(b); screen:onClose(); "
             "d = newBuyData(); d:writeStream(); d:buy()")
    check(game.ev("b.activated") == 1 and game.ev("screen.gameRegistered") == 1 and game.ev("screen.gameClosed") == 1
          and game.ev("d.written") is True and game.ev("d.bought") is True,
          "PKG-010 the game's activate, registerBrushActionEvents, onClose, writeStream and buy still run")
    game.run("b.accessError = 2")
    check(game.ev("(b:verifyAccess())") == 2 and game.ev("b:getDisplacementCost()") == (250, "costExtra")
          and game.ev("b:getSnappedRotation(0.5)") == (0.5, "rotExtra"),
          "PKG-010 the game's verifyAccess, getDisplacementCost and getSnappedRotation still run")
    game.run("f = newBrush(ConstructionBrushNewFence, {segmentValid = true})")
    check(game.ev("f:validateCurrentSegment()") == (True, "validateExtra"), "PKG-010 the game's segment check still runs")


@test
def brush_hooks_installed_once():
    game = new_game(setup=SAVE_ORIGINALS)
    game.run("HOOKED = {}; for _, n in ipairs({'verifyPlacement', 'getSnappedPosition'}) do "
             "HOOKED[n] = ConstructionBrushPlaceable[n] end; HOOKED.verifyAccess = ConstructionBrush.verifyAccess; "
             "HOOKED.onClose = ConstructionScreen.onClose; HOOKED.activate = ConstructionBrushPlaceable.activate")
    game.load_map()
    game.run("OLD = DeployablesAnywhere")
    game.load_script()
    for name in ("verifyPlacement", "getSnappedPosition"):
        check(game.ev(f"ConstructionBrushPlaceable.{name} == HOOKED.{name}"),
              f"PKG-011 {name} isn't wrapped again by the map or a second load")
    check(game.ev("ConstructionBrush.verifyAccess == HOOKED.verifyAccess and ConstructionBrushPlaceable.activate == HOOKED.activate"),
          "PKG-011 verifyAccess and activate aren't wrapped again")
    check(game.ev("OLD ~= DeployablesAnywhere"), "(setup) the second load made a new table")
    game.run("OLD.isEnabled = true; DeployablesAnywhere.isEnabled = false; "
             "b = newBrush(ConstructionBrushPlaceable, {accessError = 1})")
    check(game.ev("(b:verifyAccess())") == 1, "PKG-011 the hooks call the newest script (its free placement is off)")
    game.run("DeployablesAnywhere.isEnabled = true")
    check(game.ev("(b:verifyAccess())") is None, "PKG-011 the hooks follow the newest script's state")


@test
def brush_hooks_wait_for_construction_brush():
    game = new_game(setup=SAVE_ORIGINALS + "CB = ConstructionBrush; ConstructionBrush = nil", load_map=False)
    for name in PLACEABLE_FUNCTIONS:
        check(game.ev(f"ConstructionBrushPlaceable.{name} == ORIG.{name}"),
              f"PKG-011 without ConstructionBrush {name} isn't hooked at load")
    check(game.ev("ConstructionScreen.onClose ~= ORIG.onClose"),
          "(setup) the selling part, which doesn't need ConstructionBrush, is installed")
    game.run("ConstructionBrush = CB")
    game.load_map()
    for name in PLACEABLE_FUNCTIONS:
        check(game.ev(f"ConstructionBrushPlaceable.{name} ~= ORIG.{name}"), f"PKG-011 the map's load hooks {name}")
    check(game.ev("CB.verifyAccess ~= ORIG.verifyAccess"), "PKG-011 the map's load hooks verifyAccess")


@test
def subclass_guard_applies_the_change_once():
    game = new_game()
    game.run("h = newBrush(ConstructionBrushHusbandry); DeployablesAnywhere.adjust.x = 0.5")
    first = game.ev("h:getSnappedPosition(10, 20, 30)")
    check(abs(first[0] - 10.5) < 1e-9, f"PKG-012 the outer call applies the change once: {first}")
    check(game.ev("next(rawget(h, 'daGuards'))") is None, "PKG-012 the guard is released after the call")
    second = game.ev("h:getSnappedPosition(10, 20, 30)")
    check(abs(second[0] - 10.5) < 1e-9, "PKG-012 the next call applies it again")


@test
def missing_functions_log_warnings():
    game = new_game(setup="ConstructionBrushPlaceable.getSnappedRotation = nil; "
                          "ConstructionBrushNewFence.validateCurrentSegment = nil")
    check(game.logged("Warning: [FS25_DeployablesAnywhere] ConstructionBrushPlaceable.getSnappedRotation not found; "
                      "this part of the mod does nothing.") is not None, "PKG-013 a missing placeable brush function warns")
    check(game.logged("Warning: [FS25_DeployablesAnywhere] ConstructionBrushNewFence.validateCurrentSegment not found; "
                      "fences keep their placement limits.") is not None, "PKG-013 a missing segment check warns")
    check(len(game.logs()) == 2, f"PKG-013 nothing else is logged: {game.logs()}")
    check(game.ev("#listeners") == 1 and game.ev("ConstructionBrushPlaceable.verifyPlacement ~= nil"),
          "PKG-013 the rest still loads")
    game = new_game()
    check(game.logs() == [], "PKG-013 the husbandry brush's missing functions log nothing")
    game = new_game(setup="ConstructionBrushPlaceable.activate = nil; BuyPlaceableData = nil; ConstructionScreen = nil")
    check(game.logs() == [] and game.ev("#listeners") == 1,
          "PKG-013 no activate, BuyPlaceableData or ConstructionScreen: left out without a warning or an error")
    check(game.ev("ConstructionBrushPlaceable.activate") is None, "PKG-013 no activate function is made up")


@test
def failed_calls_are_undone_later():
    game = new_game()
    game.run("p = newPlaceable(); b = newBrush(ConstructionBrushPlaceable, {placeable = p, displacementError = 17, "
             "failUpdate = true}); screen = selectBrush(b); DeployablesAnywhere.setEnabled(true)")
    ok, err = game.ev("pcall(function() return b:updatePlaceablePosition() end)")
    check(ok is False and err == "game update failed", "PKG-020 the game's error goes on unchanged")
    check(game.ev("b.displacementError") is None and game.ev("rawget(b.cursor, 'setMessage') ~= GuiTopDownCursor.setMessage"),
          "(setup) what the failed call changed is still changed")
    check(game.ev("#DeployablesAnywhere.pendingUndos") > 0, "PKG-020 it is left for later")
    game.run("DeployablesAnywhere:update(16)")
    check(game.ev("b.displacementError") == 17 and game.ev("b.cursor.setMessage == GuiTopDownCursor.setMessage")
          and game.ev("#DeployablesAnywhere.pendingUndos") == 0,
          "PKG-020 the next update undoes it: leveling error and cursor message function back")
    game.run("b.failUpdate = false; b:updatePlaceablePosition()")
    check(game.ev("#DeployablesAnywhere.pendingUndos") == 0, "PKG-020 a call that works is undone right after it")
    # stubbed placeable checks and the probing run
    game.run("p.getHasOverlap = function() error('boom', 0) end")
    ok, _ = game.ev("pcall(function() return b:verifyPlacement(1, 2, 3, 0) end)")
    check(ok is False and game.ev("DeployablesAnywhere.isProbing") is True, "(setup) a failed probing run")
    game.run("screen:onClose()")
    check(game.ev("DeployablesAnywhere.isProbing") is False, "PKG-020 leaving construction mode undoes the probing")
    # the second run fails after its first run found a skipped error (the price function errors)
    game.run("p.getHasOverlap = nil; p.notOwned = true; DeployablesAnywhere.setEnabled(true); b.verifyRuns = 0; "
             "function b:getPrice() error('price', 0) end")
    ok, _ = game.ev("pcall(function() return b:verifyPlacement(1, 2, 3, 0) end)")
    check(ok is False and game.ev("rawget(p, 'getIsOnOwnedFarmland') ~= nil"), "(setup) stubs left after a failure")
    game.run("DeployablesAnywhere:deleteMap()")
    check(game.ev("rawget(p, 'getIsOnOwnedFarmland')") is None, "PKG-020 unloading the map undoes the stubbed checks")
    # the selling context and the subclass guard
    game = new_game()
    game.run("d = ConstructionBrushDestruct.new(nil, newCursor(0, 0, 0)); d.fail = true; pcall(d.onButtonPrimary, d)")
    check(game.ev("DeployablesAnywhere.isSelling()") is True, "(setup) selling context left after a failure")
    game.run("DeployablesAnywhere:update(16)")
    check(game.ev("DeployablesAnywhere.isSelling()") is False, "PKG-020 the next update ends the selling context")
    # the most recent change is undone first
    game.run("order = {}; x = 0; DeployablesAnywhere.addUndo(function() order[#order + 1] = 'first'; x = 1 end); "
             "DeployablesAnywhere.addUndo(function() order[#order + 1] = 'second'; x = 2 end); DeployablesAnywhere:update(16)")
    check(game.lua_list("order") == ["second", "first"] and game.ev("x") == 1,
          "PKG-020 what is left is undone the most recent change first")
    game.run("order = {}; e = DeployablesAnywhere.addUndo(function() order[#order + 1] = 'e' end); "
             "DeployablesAnywhere.removeUndo(e, false); DeployablesAnywhere:update(16)")
    check(game.lua_list("order") == [], "PKG-020 a change undone right after its call isn't undone again")


@test
def failed_click_restores_leveling_error_and_guard():
    game = new_game()
    game.run("p = newPlaceable(); b = newBrush(ConstructionBrushPlaceable, {placeable = p, displacementError = 17, "
             "failClick = true}); DeployablesAnywhere.setEnabled(true); pcall(b.onButtonPrimary, b)")
    check(game.ev("b.displacementError") is None and game.ev("rawget(b, 'daGuards').onButtonPrimary") is True,
          "(setup) after a failed click the leveling error is hidden and the guard set")
    game.run("DeployablesAnywhere:update(16)")
    check(game.ev("b.displacementError") == 17 and game.ev("rawget(b, 'daGuards').onButtonPrimary") is None,
          "PKG-020 the next update gives the leveling error back and releases the subclass guard")


@test
def leaving_construction_mode():
    game = new_game()
    game.run("A = newPlaceable({farmId = 1, notOwned = true}); g_currentMission.placeableSystem.placeables = {A}; "
             "d = ConstructionBrushDestruct.new(nil, newCursor(0, 0, 0)); d:update(0)")
    check(game.ev("A:getIsOnOwnedFarmland()") is True, "(setup) selling stubs set")
    game.run("b = newBrush(ConstructionBrushPlaceable, {displacementError = 17}); screen = selectBrush(b); "
             "press('DA_TOGGLE_FREE_PLACEMENT', 1); press('DA_TOGGLE_NO_LEVELING', 1); press('DA_AXIS_HEIGHT', 1); "
             "press('DA_AXIS_NUDGE_FORWARD', 1); press('DA_AXIS_ROTATE', 1); "
             "b.failUpdate = true; pcall(b.updatePlaceablePosition, b)")
    check(game.ev("b.displacementError") is None, "(setup) a failed call left something")
    game.run("screen:onClose()")
    check(game.ev("b.displacementError") == 17 and game.ev("#DeployablesAnywhere.pendingUndos") == 0,
          "PKG-021 leaving construction mode undoes what is left")
    check(game.ev("DeployablesAnywhere.isEnabled") is False and game.ev("DeployablesAnywhere.isNoLeveling") is False,
          "PKG-021 free placement and placing without flattening go off")
    check(game.ev("helpText('DA_TOGGLE_FREE_PLACEMENT')") == "Free placement: off"
          and game.ev("helpText('DA_TOGGLE_NO_LEVELING')") == "Flatten ground: yes", "PKG-021 the help texts follow")
    check(game.ev("DeployablesAnywhere.adjust.x") == 0 and game.ev("DeployablesAnywhere.adjust.y") == 0
          and game.ev("DeployablesAnywhere.adjust.z") == 0 and game.ev("DeployablesAnywhere.adjust.rotY") == 0
          and game.ev("DeployablesAnywhere.adjust.lock") is None, "PKG-021 the fine adjustment is reset")
    check(game.ev("rawget(A, 'getIsOnOwnedFarmland')") is None, "PKG-021 the placeables get their own land check back")
    check(game.ev("screen.gameClosed") == 1 and game.ev("screen.closeSawEnabled") is False,
          "PKG-021 all this happens before the game's own onClose, which still runs")


@test
def leaving_construction_mode_disarms_buy_without_leveling():
    for method, field in (("writeStream", "written"), ("buy", "bought")):
        game = new_game()
        game.run("p = newPlaceable(); b = newBrush(ConstructionBrushPlaceable, {placeable = p}); screen = selectBrush(b); "
                 "DeployablesAnywhere.setNoLeveling(true); g_time = 1000; b:onButtonPrimary()")
        check(game.ev("DeployablesAnywhere.skipLevelingUntil") is not None, "(setup) armed")
        game.run("screen:onClose()")
        check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None,
              f"PKG-023 {method}: leaving construction mode disarms buy without leveling")
        game.run(f"screen = selectBrush(b); g_time = 3000; d = newBuyData(); d:{method}(1, {{}})")
        check(game.ev(f"d.{field}") is True,
              f"PKG-023 {method}: a purchase within 10,000 ms after reopening construction mode is leveled as usual")


@test
def unloading_the_map():
    game = new_game()
    game.run("p = newPlaceable(); b = newBrush(ConstructionBrushPlaceable, {placeable = p, displacementError = 17}); "
             "screen = selectBrush(b); DeployablesAnywhere.setEnabled(true); DeployablesAnywhere.setNoLeveling(true); "
             "b:onButtonPrimary(); press('DA_AXIS_HEIGHT', 1); press('DA_AXIS_NUDGE_SIDE', 1); press('DA_AXIS_ROTATE', 1); "
             "b.failUpdate = true; pcall(b.updatePlaceablePosition, b)")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") is not None, "(setup) armed")
    game.run("DeployablesAnywhere:deleteMap()")
    check(game.ev("b.displacementError") == 17 and game.ev("#DeployablesAnywhere.pendingUndos") == 0,
          "PKG-022 what is left is undone")
    check(game.ev("DeployablesAnywhere.isEnabled") is False and game.ev("DeployablesAnywhere.isNoLeveling") is False,
          "PKG-022 free placement and placing without flattening are off")
    check(game.ev("next(DeployablesAnywhere.eventIds)") is None, "PKG-022 the list of the mod's keys is empty")
    check(game.ev("DeployablesAnywhere.skipLevelingUntil") is None, "PKG-022 buy without leveling is disarmed")
    check(game.ev("DeployablesAnywhere.adjust.x") == 0 and game.ev("DeployablesAnywhere.adjust.y") == 0
          and game.ev("DeployablesAnywhere.adjust.rotY") == 0 and game.ev("DeployablesAnywhere.adjust.lock") is None
          and game.ev("next(DeployablesAnywhere.axisStates)") is None, "PKG-022 the fine adjustment is reset")
