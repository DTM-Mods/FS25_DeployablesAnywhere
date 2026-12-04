# Selling and fence refunds (SELL)
Your farm's buildings, decorations and fences can always be sold in demolition mode (the sell brush), also on land
you don't own, with no key and whether free placement is on or not. Removed fence segments and panels are paid
back at what they cost to build; the server pays.

## The sell brush
- **SELL-001** Every function of the game's sell brush class (`ConstructionBrushDestruct`, or the class of the
  brush type `destruct` from the brush type manager when that global is missing) except `new`, and its `update`,
  `onButtonPrimary` and `onButtonSecondary` also when they are inherited, run in selling context. Its other fields
  are left alone. Calls can nest; the context ends when the outermost call returns.
- **SELL-002** Without a sell brush class nothing of the selling part is installed and there is no error; it is
  tried again when the map loads. The selling part is installed only once per game session: the sell brush class
  carries the marker `daSellingHooked`, so neither the map loading again nor a second load of the script (a host
  loading another savegame) wraps the selling hooks again, a removed fence is still paid back once (SELL-040), and
  the hooks call the functions of the newest loaded script.
- **SELL-003** The other selling hooks (the sell cursor, the access and farmland checks, the sell and fence
  events, the construction screen's `onClose`) are each installed only when the game has that class and function;
  a missing one is left out without a warning or an error.

## Land checks
- **SELL-010** In selling context, `AccessHandler.canFarmAccessLand` and the FarmlandManager functions
  `getIsOwnedByFarmAlongLine`, `getIsOwnedByFarmAtWorldPosition` and `getCanAccessLandAtWorldPosition` return true.
  Outside it they return the game's result.
- **SELL-011** In selling context, the FarmlandManager functions `getOwnerIdAtWorldPosition` and `getFarmlandOwner`
  return the local player's farm. Outside it, or when the player has no farm (no farm id, or the spectator farm,
  `FarmManager.SPECTATOR_FARM_ID`, 0 when that is missing), they return the game's result.
- **SELL-012** In selling context the access check of every brush skips location errors as in FREE-010 and
  FREE-011, also with free placement off; kept errors stay.
- **SELL-013** Without a mission there is no local player's farm: in selling context the land owner functions of
  SELL-011 return the game's result, no placeable counts as your farm's, and there is no error.

## Your farm's placeables
- **SELL-020** On entering selling context (any sell brush function but `deactivate` and `delete`), every placeable
  of the local player's farm in the mission's placeable list answers true to `getIsOnOwnedFarmland`. This is done
  once until it is undone (SELL-022). Placeables of other farms or of the map, placeables without that function,
  and every placeable when the player has no farm keep their own.
- **SELL-021** In selling context, the placeable under the sell cursor (`GuiTopDownCursor.getHitPlaceable`) gets the
  same when it is the farm's own; the cursor's results are passed back unchanged.
- **SELL-022** The placeables get exactly their own `getIsOnOwnedFarmland` back (their own field, or none) after
  the sell brush's `deactivate` or `delete` and when construction mode is left.
- **SELL-023** Items of other farms and of the map still can't be sold: the game's own ownership check of the sell
  brush stays. [manual]
- **SELL-024** A placeable without an owner function (`getOwnerFarmId`), and a cursor hit that isn't a table (nothing
  under the cursor), isn't your farm's: it keeps its own `getIsOnOwnedFarmland`, and there is no error.
- **SELL-025** When the map unloads, the placeables get exactly their own `getIsOnOwnedFarmland` back as in SELL-022,
  also when demolition mode is still open and construction mode was never left (PKG-022).

## The server's sell request
- **SELL-030** On the server, a sell request from a client (`SellPlaceableEvent.run` with a client's connection)
  runs with the placeable's `getIsOnOwnedFarmland` answering true, and the placeable has its own field back
  afterwards; the game's results are passed back. Without a placeable that has that function, without a
  connection, or on a client (the connection is the server's), the request is the game's, unchanged.

## Fence refunds
- **SELL-040** On the server, when a client's request removes fence panels or a segment
  (`FenceRequestDeleteSegmentPartEvent` or `FenceRequestDeleteSegmentEvent`), the fence's value (the sum of its
  segments' prices) is taken before and after the game's handling. The difference, rounded to whole money, is paid
  to the farm of the player on that connection, or to the fence's owner farm when no player farm is known, with
  `addMoney(amount, farm, MoneyType.SHOP_PROPERTY_SELL, true, true)` (`MoneyType.OTHER`, then
  `MoneyType.SHOP_PROPERTY_BUY` when that is missing).
- **SELL-041** A fence that is gone (`isDeleted`, `isDeleting`, or no longer in the mission's placeable list; without
  a placeable list it counts as still there) is worth 0, so removing its last segment pays back everything. A
  segment without a price function, or with a price that isn't a number, counts 0.
- **SELL-042** Nothing is paid when the difference is 0 or less, when no farm is known, or to the spectator farm.
  On a client (the server's reply) or without a connection or mission, the request is the game's, unchanged. The
  game's results are always passed back.
- **SELL-043** The game itself pays nothing back for removed fences, so the refund is paid once. [manual]
