# Free placement (FREE)
Free placement lets the placing tools of construction mode put an item where the game says it can't go. It skips
the location checks (land, overlaps, restricted, shop and spawn areas, water, the item's own check, blocked
leveling) and keeps the others (money, slots, the farm's build permission, items that can't be bought).

## Switching it on and off
- **FREE-001** Free placement is off when the mod loads. The key DA_TOGGLE_FREE_PLACEMENT (Ctrl+Shift+P by
  default, KEY-002) switches it on, and again off.
- **FREE-002** It switches itself off every time construction mode is left and when the map unloads (PKG-021,
  PKG-022).
- **FREE-003** It applies to the placing brushes only: ConstructionBrushPlaceable, ConstructionBrushNewFence,
  ConstructionBrushFence and ConstructionBrushTree, and their subclasses. A brush counts as one of them when its
  `isa` function says so, or else when the class is in its metatable chain (`__index` of the instance, then of each
  class). Every other brush (the sell brush, landscaping) and anything that isn't a table is left alone.
- **FREE-004** A placing brush class the game doesn't have is skipped without an error.

## Which errors are skipped
- **FREE-010** An error code is skipped only when it has a name in the `ERROR` table of ConstructionBrushPlaceable,
  ConstructionBrushNewFence or ConstructionBrush (looked up in that order) and the name contains none of `MONEY`,
  `SLOT`, `PERMISSION`, `BOUGHT` and `LIMIT`. So not enough money, no free building slot, the farm's missing build
  permission, items that can't be bought and reached limits stay enforced, and so does a code without a name.
- **FREE-011** While free placement is on, the access check of a placing brush (`verifyAccess`: land ownership,
  restricted, shop and spawn areas at the cursor) returns no error in place of a skipped error. A kept error, no
  error, and every result of other brushes or with free placement off come back unchanged, with all their values.

## Placeables
- **FREE-020** With free placement on, a placeable brush's placement check (`verifyPlacement`) first runs once
  unchanged, and during that run the access check skips nothing. If that run finds no error or a kept error, its
  result is returned as it is, and no skipped check is remembered for the cursor.
- **FREE-021** If the unchanged run returns a skipped error, the brush remembers what was skipped: the second value
  of that result (the check's own message), or else the game's text for the code (the `ERROR_MESSAGES` key of the
  same three classes, in the same order, through `g_i18n`), or else the code's name.
- **FREE-022** The check then runs a second time with these functions of the brush's preview placeable replaced:
  `getCanBePlacedAt` (true, nil), `getIsOnOwnedFarmland`, `getIsAreaOwnedByFarm` and `getCanBePlacedInWater` (true),
  `getHasOverlap` (false, nil), `getHasOverlapWithZones`, `getHasOverlapWithPlaces`, `getIsAreaBlocked` and
  `getHasOverlapWithDensityHeight` (false). Only functions the placeable has are replaced. Afterwards it has exactly
  its own fields again: a function of its own is put back, and one it inherits from its class is not left behind
  as a field. Without a preview placeable the check runs a second time unchanged.
- **FREE-023** If the second run returns no error or a kept error, that is the result. If it still returns a
  skipped error, the mod checks money and slots in its place: less money than the brush's price (when the brush
  has a `getPrice` function) gives `NOT_ENOUGH_MONEY`, no free building slot for the brush's store item (the mission's slot system) gives
  `NOT_ENOUGH_SLOTS`, and otherwise there is no error and the item can be placed.
- **FREE-024** With free placement off, or on a brush that isn't a placing brush, the placement check is the game's,
  run once and unchanged.

## Blocked terrain leveling
- **FREE-030** While free placement is on, the brush's leveling error (`displacementError`) is hidden from the
  game's position update (`updatePlaceablePosition`) and put back afterwards, unless the update set a new one. The
  update's results are passed back. A brush without a cursor gets the game's update, unchanged.
- **FREE-031** A click (`onButtonPrimary`) with free placement on while a leveling error is set arms "buy without
  leveling" for 10,000 ms of game time (POS-004), and hides the leveling error during the click. The click's
  results are passed back.
- **FREE-032** A click with free placement on and no leveling error arms nothing, unless the item is placed without
  leveling anyway (POS-002).
- **FREE-033** A click without a preview placeable, or with neither free placement nor placing without leveling
  (POS-002), is the game's click, unchanged.

## The cursor
- **FREE-040** While free placement is on, the price message at the cursor of a placeable brush ends with
  ` (free placement)`, or ` (free placement: <reasons>)` when something was skipped: the remembered skipped check
  (FREE-021) and the text of the hidden leveling error (its `ERROR_MESSAGES` text, else its name), joined by `; `.
  The leveling error isn't named when the item is placed without leveling anyway (POS-002).
- **FREE-041** All notes go in one pair of parentheses after the message, separated by `, `, in this order: free
  placement, no flattening (POS-003), locked (POS-012), height (POS-020), rotation (POS-030). A message that isn't
  text, or one with no notes, is shown unchanged, and the cursor's own message function is back in place after the
  update.

## Fences
- **FREE-050** With free placement on, the error messages that the new fence brush's segment check
  (`validateCurrentSegment`) gives the cursor are held back until the result is known. When the game finds the
  segment valid, the held messages are passed on and the game's result is returned.
- **FREE-051** When the game finds the segment invalid, it is allowed anyway (the result is true) if it has a start
  position and the farm has at least its price (the segment's `getPrice`, 0 without one). The cursor then shows
  `<price> (free placement: <first held message>)`, or `<price> (free placement)` when there was no message.
- **FREE-052** Without a current segment, without a start position, or with less money than its price, the held
  messages go to the cursor, all of their values included, and the game's result is returned.
- **FREE-053** With free placement off, or without a cursor, the segment check is the game's, unchanged.

## Multiplayer
- **FREE-060** A dedicated server accepts a placeable or a fence segment that a client placed with free placement:
  the game's server doesn't repeat the location checks when it buys the item. [manual]
