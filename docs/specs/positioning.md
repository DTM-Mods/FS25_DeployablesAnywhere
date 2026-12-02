# Precise positioning (POS)
For buildings and decorations (the placeable brushes): placing without flattening the ground, and fine adjustment
of the item under the cursor: nudge, raise or lower, and rotate in small steps, with key repeat while a key is held.

## Placing without flattening
- **POS-001** Placing without flattening is off when the mod loads. The key DA_TOGGLE_NO_LEVELING (Ctrl+Shift+G by
  default) switches it on, and again off. It applies to placeable brushes only (ConstructionBrushPlaceable and its
  subclasses, such as the husbandry brush), not to fences or trees.
- **POS-002** An item is placed without leveling when the brush is a placeable brush and placing without flattening
  is on, or its height offset isn't zero (POS-020).
- **POS-003** While an item is placed without leveling, the leveling cost (`getDisplacementCost`) is 0, the brush's
  leveling error is hidden during the position update and the click as in FREE-030, a click arms "buy without
  leveling" for 10,000 ms of game time, and the cursor shows the note `no flattening`. Otherwise the game's leveling
  cost is returned.
- **POS-004** The next placeable bought after an armed click is bought with `modifyTerrain` false when it comes within
  10,000 ms of game time: the mod sets it before the game's own `BuyPlaceableData.writeStream` (a client sends the
  purchase) or `BuyPlaceableData.buy` (single player and host). That purchase uses up the arm, also when it came too
  late (then `modifyTerrain` stays as it was). A purchase with nothing armed is unchanged.
- **POS-005** If the game's click fails with an error, the arm is taken back: nothing was bought (PKG-020).
- **POS-006** On a slope, an item placed without flattening stands on the natural terrain and the ground around it
  isn't changed. [manual]

## Nudging
- **POS-010** Each nudge step moves the item 0.1 m: away from the camera (+) or toward it (-) with
  DA_AXIS_NUDGE_FORWARD, right (+) or left (-) with DA_AXIS_NUDGE_SIDE.
- **POS-011** Away from the camera is the camera's view direction (its local -Z in world space) flat on the ground
  and of length 1; right is that direction turned to the right seen from above (x, z = -forward z, forward x). When
  the camera looks almost straight down (the flat direction's squared length is under 0.01), the camera's up
  direction (local +Y) is used instead; if that has no ground part either (its flat length is under 0.0001), away
  is world -Z and right is world +X.
- **POS-012** The first nudge locks the item at the cursor's position at that moment, so the mouse no longer moves
  it. While locked, the position passed to the game's snap (`getSnappedPosition`) is the locked x and z, at the
  terrain height of the nudged spot (locked position plus nudge offset), or at the locked height without a terrain.
  The cursor shows the note `locked`. A cursor without a position doesn't lock.
- **POS-013** The nudge offsets are added to the x and z that the game's snap returns, and the height offset to its
  y; its other results are passed back unchanged.
- **POS-014** A nudge without the construction screen, without a brush on it, or with a brush that has no cursor
  locks nothing and gives no error; the nudge offset still changes by the step.

## Height
- **POS-020** DA_AXIS_HEIGHT raises (+) or lowers (-) the item by 0.05 m per step, without a limit. An offset within
  0.001 m of zero counts as zero. While it isn't zero, the cursor shows `height +0.05 m` (the offset with its sign
  and two decimals).

## Rotation
- **POS-030** DA_AXIS_ROTATE turns the item by 1 degree per step (period +, comma -), added to the first result of
  the game's snapped rotation (`getSnappedRotation`) when that is a number; other results pass unchanged. While the
  offset rounds to a whole number of degrees other than 0, the cursor shows `rotation +1°` (with its sign).

## Holding a key
- **POS-040** A held nudge, height or rotation key gives one step when it is pressed, the next after 350 ms of game
  time, and then one every 50 ms. A gap of more than 150 ms between two calls counts as a new press; an input of 0
  ends the hold. The step goes the way of the input's sign.

## Reset
- **POS-050** DA_RESET_ADJUST (Ctrl+Shift+Backspace by default) sets nudge, height and rotation back to zero,
  unlocks the item and ends every held key.
- **POS-051** The same reset happens when a placeable brush is activated (another item is picked) and when
  construction mode is left (PKG-021). Free placement and placing without flattening stay on when another item is
  picked; they go off only when construction mode is left.
- **POS-052** Brushes that aren't placeable brushes get no offsets, and a snap called without a position is the
  game's, unchanged.
- **POS-053** A placeable brush subclass that defines the brush functions itself (ConstructionBrushHusbandry) gets
  the same behavior; when it calls the base class's function, the mod's change applies once (PKG-012).
