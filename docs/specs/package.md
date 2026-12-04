# Mod package (PKG)
What the mod ships and how its one script hooks into the game: modDesc.xml, the shipped files, installing the
hooks, undoing what the mod changes for a single call, and what happens when construction mode closes and the map
unloads.

## modDesc and files
- **PKG-001** modDesc.xml has `descVersion` 116, the English title `Deployables Anywhere`, the German title
  `Überall Platzieren`, the icon `icon_deployablesAnywhere.dds`, supports multiplayer, reads its texts from
  `translations/translation_<language>.xml` and loads the one script `scripts/DeployablesAnywhere.lua`.
- **PKG-002** The English and German descriptions and the README state the numbers of the code and the keys of
  modDesc: nudge 10 cm, raise and lower 5 cm, rotate 1°, and Ctrl+Shift (German Strg+Umschalt) with P, G, the arrow
  keys, PageUp/PageDown, Comma/Period and Backspace.
- **PKG-003** Every file the mod loads ships with it: the script, the English and German text files and the icon.
- **PKG-004** The script catches no errors (no `pcall` or `xpcall`): an error in the game or the mod shows in the
  log.

## Installing the hooks
- **PKG-010** Loading the script hooks `ConstructionBrush.verifyAccess` (and the own `verifyAccess` of each placing
  brush class that has one), the six placeable brush functions (`verifyPlacement`, `updatePlaceablePosition`,
  `onButtonPrimary`, `getDisplacementCost`, `getSnappedPosition`, `getSnappedRotation`) on
  ConstructionBrushPlaceable and, where it defines them itself, on ConstructionBrushHusbandry,
  `ConstructionBrushPlaceable.activate`, `ConstructionBrushNewFence.validateCurrentSegment`,
  `BuyPlaceableData.writeStream` and `buy`, `ConstructionScreen.registerBrushActionEvents` and `onClose`, and the
  selling hooks (SELL); and it registers the mod's event listener. The game's own functions still run.
- **PKG-011** The brush hooks are installed once: loading the script a second time or the map loading doesn't wrap
  them again, and they call the functions of the newest loaded script. Without `ConstructionBrush` none of the
  brush hooks is installed when the script loads, and they are installed when the map loads.
- **PKG-012** When a hooked function of a brush subclass calls the base class's hooked function on the same brush,
  the mod's change applies only in the outer call.
- **PKG-013** A missing ConstructionBrushPlaceable function logs the warning
  `[FS25_DeployablesAnywhere] ConstructionBrushPlaceable.<function> not found; this part of the mod does nothing.`,
  a missing `ConstructionBrushNewFence.validateCurrentSegment` logs
  `[FS25_DeployablesAnywhere] ConstructionBrushNewFence.validateCurrentSegment not found; fences keep their placement limits.`;
  the rest still loads. Without `ConstructionBrushPlaceable.activate`, `BuyPlaceableData` or `ConstructionScreen`
  those hooks are left out without a warning or an error.

## Undo after a call
- **PKG-020** What the mod changes only for one call of the game (replaced placeable functions, a hidden leveling
  error, the cursor's message function, the probing run, the selling context, the subclass guard) is undone right
  after the call. If the game's function fails with an error, the error goes on to the game (and its log)
  unchanged, and what is left is undone, the most recent change first, at the next update, when construction mode
  is left, or when the map unloads.

## Leaving construction mode and unloading the map
- **PKG-021** Leaving construction mode (the construction screen's `onClose`, before the game's own) undoes what is
  left (PKG-020), switches free placement and placing without flattening off (the help texts follow), resets the
  fine adjustment (POS-050) and gives the placeables their own `getIsOnOwnedFarmland` back (SELL-022).
- **PKG-023** Leaving construction mode also disarms "buy without leveling" (POS-004): a placeable bought after
  construction mode is opened again is bought with leveling as usual, also within 10,000 ms of the click.
- **PKG-022** When the map unloads, what is left is undone, free placement and placing without flattening are off,
  the list of the mod's keys is empty, "buy without leveling" is disarmed, the fine adjustment is reset and the
  placeables have their own `getIsOnOwnedFarmland` back (SELL-025).
