# Keys and texts (KEY)
The mod's seven actions: how modDesc declares and binds them, when the construction screen gets them, what the F1
help says about them, and the English and German texts behind them.

## Actions and default keys
- **KEY-001** modDesc declares seven actions, all in the category `ONFOOT`: DA_TOGGLE_FREE_PLACEMENT,
  DA_TOGGLE_NO_LEVELING and DA_RESET_ADJUST with axis type `HALF`, and DA_AXIS_NUDGE_FORWARD, DA_AXIS_NUDGE_SIDE,
  DA_AXIS_HEIGHT and DA_AXIS_ROTATE with axis type `FULL`.
- **KEY-002** The default keys are keyboard only (device `KB_MOUSE_DEFAULT`, no controller binding), all with left
  Ctrl and left Shift: P (free placement), G (without flattening), Up + / Down - (nudge away/toward), Right + /
  Left - (nudge right/left), PageUp + / PageDown - (height), Period + / Comma - (rotation), Backspace (reset).
- **KEY-003** Every key can be changed under Settings > Controls, and a controller button can be given to each.
  [manual]

## When the keys are there
- **KEY-010** The keys are added each time the construction screen registers its brush keys, after the game's own,
  and only for a placing brush (FREE-003): the free placement key for every placing brush, the other six only for
  placeable brushes. Each is added to the screen's list of brush keys, so the game removes it with those. Without
  that list nothing is added.
- **KEY-011** Each key is registered with the mod's table as target, to trigger on key down and not on key up, and
  active from the start; the axis keys (nudge, height, rotation) are also called every frame while held (for
  POS-040). Each gets the high help priority (`GS_PRIO_HIGH`).
- **KEY-012** Every registration starts from an empty list of the mod's keys; an action the game doesn't know (no
  `InputAction` entry) and a registration that gives no event id are skipped.

## Help texts
- **KEY-020** The F1 help names each key: the toggles show their state (`Free placement: off` /
  `Free placement: ON`, `Flatten ground: yes` / `Flatten ground: NO`) and change as soon as the state changes; the
  others read `Nudge forward/back`, `Nudge left/right`, `Raise/lower (fine)`, `Rotate 1°` and
  `Reset nudge/height/rotation`.
- **KEY-021** Without the game's input binding, changing a state updates no text and gives no error.

## Texts
- **KEY-030** The English and German text files have the same keys: every `da_` text the script uses, and the
  control names `input_<action>` for the three half-axis actions and `input_<action>_1` / `input_<action>_2` for
  the four full-axis actions. No text is empty.
- **KEY-031** The English control names are: `Free placement (construction mode)`, `Place without flattening
  (construction mode)`, `Nudge item away from camera` / `Nudge item toward camera`, `Nudge item right` /
  `Nudge item left`, `Raise item (fine)` / `Lower item (fine)`, `Rotate item 1° (+)` / `Rotate item 1° (-)` and
  `Reset nudge, height and rotation`.
- **KEY-032** The English cursor notes are `free placement`, `no flattening`, `locked`, `height %s m` and
  `rotation %s°`.
