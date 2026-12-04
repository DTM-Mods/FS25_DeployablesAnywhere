"""Selling and fence refunds (docs/specs/selling.md, SELL): the sell brush, land checks, your farm's placeables,
the server's sell request and the fence refunds."""
from harness import check, new_game, test

# A sell brush method that runs a function, so a test can look at the game from inside selling context
PROBE = "function ConstructionBrushDestruct:probe(f) return f() end"


def sell_game(setup=""):
    game = new_game(setup=PROBE + "\n" + setup)
    game.run("d = ConstructionBrushDestruct.new(nil, newCursor(0, 0, 0))")
    return game


def inside(game, expr):
    """Evaluates expr inside selling context (a sell brush method)."""
    return game.ev(f"d:probe(function() return {expr} end)")


@test
def sell_brush_methods_run_in_selling_context():
    game = sell_game()
    for name in ("activate", "update", "onButtonPrimary", "deactivate", "delete"):
        game.run(f"destructCalls = {{}}; d:{name}(0)")
        check(game.ev("destructCalls[1].selling") is True, f"SELL-001 the sell brush's {name} runs in selling context")
        check(game.ev("DeployablesAnywhere.isSelling()") is False, f"SELL-001 the context ends when {name} returns")
    game.run("d:onButtonSecondary()")
    check(game.ev("secondaryCalls[1]") is True, "SELL-001 the inherited onButtonSecondary runs in selling context")
    check(game.ev("rawget(ConstructionBrushDestruct, 'verifyAccess')") is None,
          "SELL-001 other inherited functions aren't given to the sell brush")
    game.run("destructCalls = {}; ConstructionBrushDestruct.new(nil)")
    check(game.ev("destructCalls[1].selling") is False, "SELL-001 new is not wrapped")
    check(game.ev("ConstructionBrushDestruct.SOME_VALUE") == 5, "SELL-001 other fields are left alone")
    game.run("destructCalls = {}; d.nested = true; d:onButtonPrimary()")
    check(game.ev("destructCalls[2].name") == "update" and game.ev("destructCalls[2].depth") == 2,
          "SELL-001 calls nest")
    check(game.ev("DeployablesAnywhere.isSelling()") is False and game.ev("DeployablesAnywhere.sellingDepth") == 0,
          "SELL-001 the context ends when the outermost call returns")
    check(game.ev("d:onButtonPrimary()") == ("sellClicked", "sellExtra"), "SELL-001 the results pass back")


@test
def sell_brush_from_the_brush_type_manager():
    game = new_game(setup="D2 = ConstructionBrushDestruct; ConstructionBrushDestruct = nil; "
                          "g_constructionBrushTypeManager = {getClassObjectByTypeName = function(self, name) "
                          "if name == 'destruct' then return D2 end end}")
    game.run("destructCalls = {}; x = newInstance(D2, {}); x:update(0)")
    check(game.ev("destructCalls[1].selling") is True,
          "SELL-001 without the global, the class of the brush type destruct is used")


@test
def selling_part_needs_a_sell_brush_class():
    game = new_game(setup="D2 = ConstructionBrushDestruct; ConstructionBrushDestruct = nil; "
                          "ORIG_OWNER = FarmlandManager.getFarmlandOwner", load_map=False)
    check(game.ev("rawget(D2, 'daSellingHooked')") is None and game.ev("FarmlandManager.getFarmlandOwner == ORIG_OWNER"),
          "SELL-002 without a sell brush class nothing of the selling part is installed")
    check(game.ev("#listeners") == 1 and game.logs() == [], "SELL-002 and there is no error or log line")
    game.run("ConstructionBrushDestruct = D2")
    game.load_map()
    check(game.ev("rawget(D2, 'daSellingHooked')") is True and game.ev("FarmlandManager.getFarmlandOwner ~= ORIG_OWNER"),
          "SELL-002 it is tried again when the map loads")
    game.run("HOOKED = FarmlandManager.getFarmlandOwner; HOOKED_UPDATE = ConstructionBrushDestruct.update")
    game.load_map()
    check(game.ev("FarmlandManager.getFarmlandOwner == HOOKED and ConstructionBrushDestruct.update == HOOKED_UPDATE"),
          "SELL-002 the map loading again doesn't install it again")


@test
def selling_part_installed_once_per_session():
    # A host loading a second savegame: the script is sourced again (a new table) and the map loads again
    game = new_game(setup="HOOK_COUNT = 0")
    game.run("HOOKED = {owner = FarmlandManager.getFarmlandOwner, update = ConstructionBrushDestruct.update, "
             "sell = SellPlaceableEvent.run, part = FenceRequestDeleteSegmentPartEvent.run, "
             "seg = FenceRequestDeleteSegmentEvent.run, close = ConstructionScreen.onClose}; OLD = DeployablesAnywhere")
    game.load_script()
    game.load_map()
    check(game.ev("OLD ~= DeployablesAnywhere"), "(setup) the second load made a new table")
    check(game.ev("rawget(ConstructionBrushDestruct, 'daSellingHooked')") is True,
          "SELL-002 the marker is on the sell brush class")
    for key, expr in (("owner", "FarmlandManager.getFarmlandOwner"), ("update", "ConstructionBrushDestruct.update"),
                      ("sell", "SellPlaceableEvent.run"), ("part", "FenceRequestDeleteSegmentPartEvent.run"),
                      ("seg", "FenceRequestDeleteSegmentEvent.run")):
        check(game.ev(f"{expr} == HOOKED.{key}"), f"SELL-002 a second load of the script doesn't wrap {expr} again")
    fence_event(game, fields=", removeSegments = {2}")
    game.run("ev:run(newConnection(false, 3))")
    check(game.ev("#moneyAdded") == 1 and game.ev("moneyAdded[1].amount") == 200,
          "SELL-002 after a second load a removed fence segment is paid back once")
    game.run("OLD.sellingDepth = 99; d = ConstructionBrushDestruct.new(nil, newCursor(0, 0, 0)); "
             "destructCalls = {}; d:update(0)")
    check(game.ev("destructCalls[1].selling") is True and game.ev("DeployablesAnywhere.sellingDepth") == 0,
          "SELL-002 the hooks call the functions of the newest loaded script")


@test
def missing_selling_hooks_are_left_out():
    game = sell_game(setup="AccessHandler = nil; FenceRequestDeleteSegmentEvent = nil; SellPlaceableEvent = nil; "
                           "FarmlandManager.getFarmlandOwner = nil; GuiTopDownCursor.getHitPlaceable = nil; "
                           "ConstructionScreen = nil")
    check(game.ev("rawget(ConstructionBrushDestruct, 'daSellingHooked')") is True and game.logs() == [],
          "SELL-003 missing classes and functions are left out without a warning or an error")
    check(game.ev("rawget(FarmlandManager, 'getFarmlandOwner')") is None
          and game.ev("rawget(GuiTopDownCursor, 'getHitPlaceable')") is None,
          "SELL-003 a missing function isn't created")
    check(inside(game, "g_farmlandManager:getOwnerIdAtWorldPosition()") == 1,
          "SELL-003 the hooks the game has still work")


@test
def land_checks_pass_in_selling_context():
    game = sell_game()
    checks = ["accessHandler:canFarmAccessLand(1, 0, 0)", "g_farmlandManager:getIsOwnedByFarmAlongLine()",
              "g_farmlandManager:getIsOwnedByFarmAtWorldPosition()", "g_farmlandManager:getCanAccessLandAtWorldPosition()"]
    for expr in checks:
        check(game.ev(expr) is False, f"SELL-010 outside selling context {expr} is the game's")
        check(inside(game, expr) is True, f"SELL-010 in selling context {expr} is true")


@test
def land_owner_is_your_farm_in_selling_context():
    game = sell_game()
    for fn in ("getOwnerIdAtWorldPosition", "getFarmlandOwner"):
        check(game.ev(f"g_farmlandManager:{fn}()") == 7, f"SELL-011 outside selling context {fn} is the game's")
        check(inside(game, f"g_farmlandManager:{fn}()") == 1, f"SELL-011 in selling context {fn} is your farm")
    game.run("g_currentMission.farmId = 0")
    check(inside(game, "g_farmlandManager:getFarmlandOwner()") == 7, "SELL-011 the spectator farm: the game's result")
    game.run("g_currentMission.farmId = nil")
    check(inside(game, "g_farmlandManager:getFarmlandOwner()") == 7, "SELL-011 no farm id: the game's result")
    game.run("FarmManager.SPECTATOR_FARM_ID = 9; g_currentMission.farmId = 9")
    check(inside(game, "g_farmlandManager:getFarmlandOwner()") == 7, "SELL-011 FarmManager.SPECTATOR_FARM_ID is used")
    game.run("g_currentMission.farmId = 0")
    check(inside(game, "g_farmlandManager:getFarmlandOwner()") == 0, "SELL-011 farm 0 isn't the spectator farm then")
    game.run("FarmManager = nil; g_currentMission.farmId = 0")
    check(inside(game, "g_farmlandManager:getFarmlandOwner()") == 7, "SELL-011 without FarmManager the spectator farm is 0")


@test
def access_check_skips_location_errors_while_selling():
    game = sell_game()
    game.run("l = newBrush(ConstructionBrushLandscaping, {accessError = 1, accessExtra = 'e'})")
    check(game.ev("l:verifyAccess(0, 0, 0)") == (1, "e"), "SELL-012 outside selling context: the access error stays")
    check(inside(game, "l:verifyAccess(0, 0, 0)") is None,
          "SELL-012 in selling context any brush skips location errors, free placement off")
    game.run("l.accessError = 2")
    check(inside(game, "l:verifyAccess(0, 0, 0)") == (2, "e"), "SELL-012 kept errors stay")


def farm_placeables(game):
    game.run("A = newPlaceable({farmId = 1, notOwned = true}); B = newPlaceable({farmId = 2, notOwned = true}); "
             "C = newPlaceable({notOwned = true}); D = {getOwnerFarmId = function() return 1 end}; "
             "g_currentMission.placeableSystem.placeables = {A, B, C, D}")


@test
def your_farm_placeables_count_as_on_your_land():
    game = sell_game()
    farm_placeables(game)
    check(inside(game, "A:getIsOnOwnedFarmland()") is True, "SELL-020 your farm's placeable answers true")
    check(inside(game, "B:getIsOnOwnedFarmland()") is False, "SELL-020 another farm's keeps its own")
    check(inside(game, "C:getIsOnOwnedFarmland()") is False, "SELL-020 the map's keeps its own")
    check(game.ev("rawget(D, 'getIsOnOwnedFarmland')") is None, "SELL-020 one without the function gets none")
    check(game.ev("A:getIsOnOwnedFarmland()") is True, "SELL-020 it stays until it is undone")
    game.run("E = newPlaceable({farmId = 1, notOwned = true}); table.insert(g_currentMission.placeableSystem.placeables, E)")
    check(inside(game, "E:getIsOnOwnedFarmland()") is False, "SELL-020 it is done once until it is undone")
    game.run("d:deactivate()")
    check(inside(game, "E:getIsOnOwnedFarmland()") is True, "SELL-020 after the undo, entering again does it again")
    game = sell_game()
    farm_placeables(game)
    game.run("g_currentMission.farmId = 0")
    check(inside(game, "A:getIsOnOwnedFarmland()") is False, "SELL-020 a player without a farm: every placeable keeps its own")
    game = sell_game(setup="function ConstructionBrushDestruct:deactivate() sawA = A:getIsOnOwnedFarmland() end; "
                           "function ConstructionBrushDestruct:delete() sawA2 = A:getIsOnOwnedFarmland() end")
    farm_placeables(game)
    game.run("d:deactivate(); d:delete()")
    check(game.ev("sawA") is False and game.ev("sawA2") is False, "SELL-020 deactivate and delete don't do it")
    game = sell_game()
    game.run("g_currentMission.placeableSystem = nil")
    check(inside(game, "1") == 1, "SELL-020 without a placeable list there is no error")


@test
def hit_placeable_of_your_farm():
    game = sell_game()
    game.run("H = newPlaceable({farmId = 1, notOwned = true}); d.cursor.hit = H")
    game.run("d.hitOwned = nil; d:onButtonPrimary()")
    check(game.ev("d.hitOwned") is True, "SELL-021 the placeable under the sell cursor answers true when it is yours")
    game.run("restore = DeployablesAnywhere.restoreSellingStubs(); H2 = newPlaceable({farmId = 1, notOwned = true}); "
             "d.cursor.hit = H2")
    check(game.ev("d.cursor:getHitPlaceable() == H2") and game.ev("select(2, d.cursor:getHitPlaceable())") == "hitExtra",
          "SELL-021 the cursor's results pass back unchanged")
    check(game.ev("H2:getIsOnOwnedFarmland()") is False, "SELL-021 outside selling context nothing is changed")
    game.run("H3 = newPlaceable({farmId = 2, notOwned = true}); d.cursor.hit = H3; d:onButtonPrimary()")
    check(game.ev("d.hitOwned") is False, "SELL-021 another farm's placeable keeps its own")


@test
def placeables_get_their_own_function_back():
    for how in ("d:deactivate()", "d:delete()", "newScreen(d):onClose()"):
        game = sell_game()
        farm_placeables(game)
        game.run("own = function() return 'own' end; rawset(A, 'getIsOnOwnedFarmland', own); "
                 "F = newPlaceable({farmId = 1, notOwned = true}); table.insert(g_currentMission.placeableSystem.placeables, F)")
        inside(game, "1")
        check(game.ev("F:getIsOnOwnedFarmland()") is True and game.ev("A:getIsOnOwnedFarmland()") is True,
              "(setup) stubbed")
        game.run(how)
        check(game.ev("rawget(A, 'getIsOnOwnedFarmland') == own"), f"SELL-022 after {how} its own field is back")
        check(game.ev("rawget(F, 'getIsOnOwnedFarmland')") is None and game.ev("F:getIsOnOwnedFarmland()") is False,
              f"SELL-022 after {how} one without its own field has none")
        check(game.ev("DeployablesAnywhere.hasSellingStubs") is False, f"SELL-022 after {how} it can be done again")


@test
def unloading_the_map_with_demolition_mode_open():
    game = sell_game()
    farm_placeables(game)
    game.run("own = function() return 'own' end; rawset(A, 'getIsOnOwnedFarmland', own); "
             "F = newPlaceable({farmId = 1, notOwned = true}); table.insert(g_currentMission.placeableSystem.placeables, F)")
    inside(game, "1")
    check(game.ev("F:getIsOnOwnedFarmland()") is True and game.ev("DeployablesAnywhere.hasSellingStubs") is True,
          "(setup) stubbed, demolition mode still open")
    # no deactivate, no delete, no onClose: only the map unloading
    game.run("DeployablesAnywhere:deleteMap()")
    check(game.ev("rawget(A, 'getIsOnOwnedFarmland') == own"),
          "SELL-025 PKG-022 when the map unloads its own field is back")
    check(game.ev("rawget(F, 'getIsOnOwnedFarmland')") is None and game.ev("F:getIsOnOwnedFarmland()") is False,
          "SELL-025 when the map unloads one without its own field has none")
    check(game.ev("DeployablesAnywhere.hasSellingStubs") is False and game.ev("next(DeployablesAnywhere.sellingStubs)") is None,
          "SELL-025 when the map unloads nothing stays stubbed")


@test
def server_sell_request():
    game = sell_game()
    game.run("P = newPlaceable({farmId = 1, notOwned = true}); ev = {placeable = P, run = SellPlaceableEvent.run}")
    check(game.ev("ev:run(newConnection(false, 1))") == ("sold", "soldExtra"), "SELL-030 the game's results pass back")
    check(game.ev("ev.sawOwned") is True, "SELL-030 a client's sell request runs with the land check answering true")
    check(game.ev("rawget(P, 'getIsOnOwnedFarmland')") is None, "SELL-030 afterwards the placeable has its own field back")
    game.run("own = function() return false end; rawset(P, 'getIsOnOwnedFarmland', own); ev:run(newConnection(false, 1))")
    check(game.ev("ev.sawOwned") is True and game.ev("rawget(P, 'getIsOnOwnedFarmland') == own"),
          "SELL-030 an own function is replaced and put back")
    game.run("rawset(P, 'getIsOnOwnedFarmland', nil); ev:run(newConnection(true))")
    check(game.ev("ev.sawOwned") is False, "SELL-030 on a client (the server's connection) the request is the game's")
    game.run("ev:run(nil)")
    check(game.ev("ev.sawOwned") is False, "SELL-030 without a connection the request is the game's")
    game.run("ev.placeable = {}")
    check(game.ev("ev:run(newConnection(false, 1))") == ("sold", "soldExtra") and game.ev("ev.sawOwned") is False
          and game.ev("rawget(ev.placeable, 'getIsOnOwnedFarmland')") is None,
          "SELL-030 a placeable without the function: the game's request")
    game.run("ev.placeable = nil")
    check(game.ev("ev:run(newConnection(false, 1))") == ("sold", "soldExtra"), "SELL-030 no placeable: the game's request")


def fence_event(game, cls="FenceRequestDeleteSegmentPartEvent", prices="{100, 200, 300}", fields=""):
    game.run(f"F = newFence(5, {prices}); ev = {{fencePlaceable = F, run = {cls}.run{fields}}}; moneyAdded = {{}}")


@test
def fence_refunds_are_paid():
    for cls in ("FenceRequestDeleteSegmentPartEvent", "FenceRequestDeleteSegmentEvent"):
        game = new_game()
        fence_event(game, cls, fields=", removeSegments = {2}")
        check(game.ev("ev:run(newConnection(false, 3))") == ("fenceRun", "fenceExtra"), f"SELL-042 {cls}: results pass back")
        check(game.ev("#moneyAdded") == 1, f"SELL-040 {cls}: one payment")
        m = game.ev("moneyAdded[1]")
        check(m.amount == 200 and m.farmId == 3, f"SELL-040 {cls}: the removed value goes to the player's farm")
        check(m.moneyType == "SHOP_PROPERTY_SELL" and m.addChange is True and m.showChange is True,
              f"SELL-040 {cls}: addMoney(amount, farm, MoneyType.SHOP_PROPERTY_SELL, true, true)")
    game = new_game()
    fence_event(game, fields=", newPrices = {[1] = 40}")
    game.run("ev:run(newConnection(false, 3))")
    check(game.ev("moneyAdded[1].amount") == 60, "SELL-040 removing panels pays the drop in the segment's price")
    for before, after, want in ((100.5, 0, 101), (100.4, 0, 100)):
        game = new_game()
        fence_event(game, prices=f"{{{before}}}", fields=f", newPrices = {{[1] = {after}}}")
        game.run("ev:run(newConnection(false, 3))")
        check(game.ev("moneyAdded[1].amount") == want, f"SELL-040 {before} is rounded to {want}")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("ev:run(newConnection(false))")
    check(game.ev("moneyAdded[1].farmId") == 5, "SELL-040 no player farm known: the fence's owner farm")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("g_currentMission.getPlayerByConnection = nil; ev:run(newConnection(false, 3))")
    check(game.ev("moneyAdded[1].farmId") == 5, "SELL-040 without getPlayerByConnection: the owner farm")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("MoneyType.SHOP_PROPERTY_SELL = nil; ev:run(newConnection(false, 3))")
    check(game.ev("moneyAdded[1].moneyType") == "OTHER", "SELL-040 without SHOP_PROPERTY_SELL: MoneyType.OTHER")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("MoneyType.SHOP_PROPERTY_SELL = nil; MoneyType.OTHER = nil; ev:run(newConnection(false, 3))")
    check(game.ev("moneyAdded[1].moneyType") == "SHOP_PROPERTY_BUY", "SELL-040 then MoneyType.SHOP_PROPERTY_BUY")


@test
def gone_fence_is_worth_nothing():
    for how, fields in (("isDeleted", ", deleteFence = true"), ("not in the list", ", removeFromList = true")):
        game = new_game()
        fence_event(game, fields=fields)
        game.run("ev:run(newConnection(false, 3))")
        check(game.ev("#moneyAdded") == 1 and game.ev("moneyAdded[1].amount") == 600,
              f"SELL-041 a fence that is gone ({how}) pays back everything")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("F.isDeleting = true; ev:run(newConnection(false, 3))")
    check(game.ev("#moneyAdded") == 0, "SELL-041 a fence being deleted is worth 0 (before too: nothing to pay)")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("g_currentMission.placeableSystem = nil; ev:run(newConnection(false, 3))")
    check(game.ev("moneyAdded[1].amount") == 100, "SELL-041 without a placeable list the fence isn't gone")
    game = new_game()
    game.run("F = newFence(5, {100, 200}); F.fence.segments[3] = {}; F.fence.segments[4] = newSegment(0, 'x'); "
             "F.fence.segments[5] = 'nope'")
    check(game.ev("DeployablesAnywhere.getFenceValue(F)") == 300,
          "SELL-041 segments without a price function, with a price that isn't a number, or that aren't tables count 0")
    check(game.ev("DeployablesAnywhere.getFenceValue({})") == 0 and game.ev("DeployablesAnywhere.getFenceValue(nil)") == 0,
          "SELL-041 something that isn't a fence is worth 0")
    game.run("G = newPlaceable({fence = 'x'}); table.insert(g_currentMission.placeableSystem.placeables, G)")
    check(game.ev("DeployablesAnywhere.getFenceValue(G)") == 0, "SELL-041 a fence without segments is worth 0")


@test
def no_refund_cases():
    cases = [(", newPrices = {[1] = 100}", "newConnection(false, 3)", "a difference of 0"),
             (", newPrices = {[1] = 150}", "newConnection(false, 3)", "a negative difference"),
             (", removeSegments = {1}", "newConnection(false, 0)", "the spectator farm")]
    for fields, conn, why in cases:
        game = new_game()
        fence_event(game, fields=fields)
        game.run(f"r1, r2 = ev:run({conn})")
        check(game.ev("#moneyAdded") == 0, f"SELL-042 nothing is paid for {why}")
        check(game.ev("r1") == "fenceRun" and game.ev("r2") == "fenceExtra", f"SELL-042 {why}: results pass back")
    game = new_game()
    game.run("F = newFence(nil, {100}); ev = {fencePlaceable = F, run = FenceRequestDeleteSegmentEvent.run, "
             "removeSegments = {1}}; ev:run(newConnection(false))")
    check(game.ev("#moneyAdded") == 0, "SELL-042 no farm known: nothing is paid")
    for conn, why in (("newConnection(true, 3)", "on a client"), ("nil", "without a connection")):
        game = new_game()
        fence_event(game, fields=", removeSegments = {1}")
        check(game.ev(f"ev:run({conn})") == ("fenceRun", "fenceExtra") and game.ev("#F.fence.segments") == 2,
              f"SELL-042 {why} the game's request runs")
        check(game.ev("#moneyAdded") == 0, f"SELL-042 {why} nothing is paid")
    game = new_game()
    fence_event(game, fields=", removeSegments = {1}")
    game.run("M = g_currentMission; g_currentMission = nil; r1, r2 = ev:run(newConnection(false, 3)); g_currentMission = M")
    check(game.ev("r1") == "fenceRun" and game.ev("#moneyAdded") == 0, "SELL-042 without a mission nothing is paid")


@test
def no_mission_means_no_own_farm():
    game = sell_game()
    farm_placeables(game)
    game.run("M = g_currentMission; g_currentMission = nil")
    for fn in ("getOwnerIdAtWorldPosition", "getFarmlandOwner"):
        check(inside(game, f"g_farmlandManager:{fn}()") == 7, f"SELL-013 without a mission {fn} is the game's")
    check(game.ev("DeployablesAnywhere.isOwnFarmPlaceable(A)") is False,
          "SELL-013 without a mission no placeable counts as your farm's")
    game.run("H = newPlaceable({farmId = 1, notOwned = true}); d.cursor.hit = H; d:onButtonPrimary()")
    check(game.ev("d.hitOwned") is False, "SELL-013 without a mission the placeable under the cursor keeps its own")
    game.run("g_currentMission = M")


@test
def placeable_without_owner_function():
    game = sell_game()
    game.run("N = {getIsOnOwnedFarmland = function() return 'own' end}; X = newPlaceable({farmId = 1, notOwned = true}); "
             "g_currentMission.placeableSystem.placeables = {N, X}")
    check(inside(game, "N:getIsOnOwnedFarmland()") == "own" and inside(game, "X:getIsOnOwnedFarmland()") is True,
          "SELL-024 a placeable without getOwnerFarmId keeps its own land check (yours still answer true)")
    game.run("d.cursor.hit = N")
    game.run("d:onButtonPrimary()")
    check(game.ev("N:getIsOnOwnedFarmland()") == "own", "SELL-024 under the cursor too, without an error")
    for hit in ("nil", "'not a table'"):
        game.run(f"d.cursor.hit = {hit}; d.hitOwned = nil")
        check(inside(game, "(d.cursor:getHitPlaceable())") == game.ev(hit),
              f"SELL-024 a cursor hit that isn't a table ({hit}) passes back without an error")
