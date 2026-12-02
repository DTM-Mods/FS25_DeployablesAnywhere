"""Keys and texts (docs/specs/keys.md, KEY): the actions in modDesc, registering them, the help and l10n texts."""
import re

from harness import MODDESC, ROOT, SCRIPTS, check, l10n, new_game, test

HALF = ["DA_TOGGLE_FREE_PLACEMENT", "DA_TOGGLE_NO_LEVELING", "DA_RESET_ADJUST"]
FULL = ["DA_AXIS_NUDGE_FORWARD", "DA_AXIS_NUDGE_SIDE", "DA_AXIS_HEIGHT", "DA_AXIS_ROTATE"]
AXES = set(FULL)


@test
def moddesc_declares_seven_actions():
    actions = {a.get("name"): a for a in MODDESC.find("actions")}
    check(sorted(actions) == sorted(HALF + FULL), f"KEY-001 the seven actions: {sorted(actions)}")
    for name, a in actions.items():
        check(a.get("category") == "ONFOOT", f"KEY-001 {name} is in the category ONFOOT")
        want = "FULL" if name in FULL else "HALF"
        check(a.get("axisType") == want, f"KEY-001 {name} has axis type {want}")


@test
def default_keys():
    want = {
        "DA_TOGGLE_FREE_PLACEMENT": [("KEY_lctrl KEY_lshift KEY_p", None)],
        "DA_TOGGLE_NO_LEVELING": [("KEY_lctrl KEY_lshift KEY_g", None)],
        "DA_AXIS_NUDGE_FORWARD": [("KEY_lctrl KEY_lshift KEY_up", "+"), ("KEY_lctrl KEY_lshift KEY_down", "-")],
        "DA_AXIS_NUDGE_SIDE": [("KEY_lctrl KEY_lshift KEY_right", "+"), ("KEY_lctrl KEY_lshift KEY_left", "-")],
        "DA_AXIS_HEIGHT": [("KEY_lctrl KEY_lshift KEY_pageup", "+"), ("KEY_lctrl KEY_lshift KEY_pagedown", "-")],
        "DA_AXIS_ROTATE": [("KEY_lctrl KEY_lshift KEY_period", "+"), ("KEY_lctrl KEY_lshift KEY_comma", "-")],
        "DA_RESET_ADJUST": [("KEY_lctrl KEY_lshift KEY_backspace", None)],
    }
    bindings = {ab.get("action"): ab for ab in MODDESC.find("inputBinding")}
    check(sorted(bindings) == sorted(want), "KEY-002 every action has a default binding")
    for action, keys in want.items():
        got = [(b.get("input"), b.get("axisComponent")) for b in bindings[action]]
        check(got == keys, f"KEY-002 {action} is bound to {keys}, got {got}")
        devices = {b.get("device") for b in bindings[action]}
        check(devices == {"KB_MOUSE_DEFAULT"}, f"KEY-002 {action} has keyboard bindings only: {devices}")


def registered(game, name):
    return game.ev(f"inputEvents['{name}']")


@test
def keys_registered_for_placing_brushes():
    game = new_game()
    game.run("b = newBrush(ConstructionBrushPlaceable); screen = selectBrush(b)")
    ids = game.lua_list("screen.brushEvents")
    check(len(ids) == 7, f"KEY-010 a placeable brush gets all seven keys: {ids}")
    for name in HALF + FULL:
        check(game.ev(f"DeployablesAnywhere.eventIds['{name}']") in ids,
              f"KEY-010 {name} is in the screen's list of brush keys")
    check(game.ev("screen.gameRegistered") == 1 and game.ev("screen.gameRegisteredAfterMod") is False,
          "KEY-010 the keys are added after the game's own")
    for cls in ("ConstructionBrushNewFence", "ConstructionBrushFence", "ConstructionBrushTree"):
        game = new_game()
        game.run(f"screen = selectBrush(newBrush({cls}))")
        check(game.lua_list("keys(DeployablesAnywhere.eventIds)") == ["DA_TOGGLE_FREE_PLACEMENT"]
              and game.ev("#screen.brushEvents") == 1, f"KEY-010 a {cls} gets only the free placement key")
    for cls in ("ConstructionBrushLandscaping", "ConstructionBrushDestruct"):
        game = new_game()
        game.run(f"screen = selectBrush(newBrush({cls}))")
        check(game.ev("#screen.brushEvents") == 0 and game.ev("#inputEventList") == 0,
              f"KEY-010 a {cls} gets no keys")
    game = new_game()
    game.run("screen = newScreen(newBrush(ConstructionBrushPlaceable), false); screen:registerBrushActionEvents()")
    check(game.ev("#inputEventList") == 0, "KEY-010 without the screen's list of brush keys nothing is added")


@test
def key_registration_parameters():
    game = new_game()
    game.run("b = newBrush(ConstructionBrushPlaceable); screen = selectBrush(b)")
    callbacks = {"DA_TOGGLE_FREE_PLACEMENT": "onToggleFreePlacement", "DA_TOGGLE_NO_LEVELING": "onToggleNoLeveling",
                 "DA_AXIS_NUDGE_FORWARD": "onAxisNudgeForward", "DA_AXIS_NUDGE_SIDE": "onAxisNudgeSide",
                 "DA_AXIS_HEIGHT": "onAxisHeight", "DA_AXIS_ROTATE": "onAxisRotate",
                 "DA_RESET_ADJUST": "onResetAdjust"}
    for name, cb in callbacks.items():
        e = registered(game, name)
        check(game.ev(f"inputEvents['{name}'].target == DeployablesAnywhere"), f"KEY-011 {name} targets the mod's table")
        check(game.ev(f"inputEvents['{name}'].callback == DeployablesAnywhere.{cb}"), f"KEY-011 {name} calls {cb}")
        check(e.triggerUp is False and e.triggerDown is True and e.startActive is True,
              f"KEY-011 {name} triggers on key down, not up, and is active from the start")
        check(e.triggerAlways is (name in AXES), f"KEY-011 {name} is called every frame while held: {name in AXES}")
        check(e.priority == 3, f"KEY-011 {name} has the high help priority")


@test
def registration_starts_empty_and_skips_unknown():
    game = new_game()
    game.run("screen = selectBrush(newBrush(ConstructionBrushPlaceable)); screen2 = selectBrush(newBrush(ConstructionBrushLandscaping))")
    check(game.ev("next(DeployablesAnywhere.eventIds)") is None, "KEY-012 every registration starts from an empty list")
    game = new_game()
    game.run("InputAction.DA_RESET_ADJUST = nil; screen = selectBrush(newBrush(ConstructionBrushPlaceable))")
    check(game.ev("#screen.brushEvents") == 6 and game.ev("DeployablesAnywhere.eventIds.DA_RESET_ADJUST") is None,
          "KEY-012 an action the game doesn't know is skipped")
    game = new_game()
    game.run("registerReturnsNoId = true; screen = selectBrush(newBrush(ConstructionBrushPlaceable))")
    check(game.ev("#screen.brushEvents") == 0 and game.ev("next(DeployablesAnywhere.eventIds)") is None,
          "KEY-012 a registration without an event id is skipped")


@test
def help_texts_follow_the_state():
    game = new_game()
    game.run("screen = selectBrush(newBrush(ConstructionBrushPlaceable))")
    want = {"DA_TOGGLE_FREE_PLACEMENT": "Free placement: off", "DA_TOGGLE_NO_LEVELING": "Flatten ground: yes",
            "DA_AXIS_NUDGE_FORWARD": "Nudge forward/back", "DA_AXIS_NUDGE_SIDE": "Nudge left/right",
            "DA_AXIS_HEIGHT": "Raise/lower (fine)", "DA_AXIS_ROTATE": "Rotate 1°",
            "DA_RESET_ADJUST": "Reset nudge/height/rotation"}
    for name, text in want.items():
        check(game.ev(f"helpText('{name}')") == text, f"KEY-020 {name} reads {text!r}")
    game.run("press('DA_TOGGLE_FREE_PLACEMENT', 1)")
    check(game.ev("helpText('DA_TOGGLE_FREE_PLACEMENT')") == "Free placement: ON", "KEY-020 free placement on: ON")
    check(game.ev("helpText('DA_TOGGLE_NO_LEVELING')") == "Flatten ground: yes", "KEY-020 each toggle its own state")
    game.run("press('DA_TOGGLE_NO_LEVELING', 1)")
    check(game.ev("helpText('DA_TOGGLE_NO_LEVELING')") == "Flatten ground: NO", "KEY-020 without flattening on: NO")
    game.run("DeployablesAnywhere.setEnabled(false)")
    check(game.ev("helpText('DA_TOGGLE_FREE_PLACEMENT')") == "Free placement: off", "KEY-020 the text follows at once")
    game.run("DeployablesAnywhere.setNoLeveling(false)")
    check(game.ev("helpText('DA_TOGGLE_NO_LEVELING')") == "Flatten ground: yes", "KEY-020 back to yes")
    check(game.ev("helpText('DA_AXIS_HEIGHT')") == "Raise/lower (fine)", "KEY-020 the other texts stay")


@test
def no_input_binding_no_error():
    game = new_game()
    game.run("screen = selectBrush(newBrush(ConstructionBrushPlaceable)); g_inputBinding = nil; "
             "DeployablesAnywhere.setEnabled(true); DeployablesAnywhere.setNoLeveling(true)")
    check(game.ev("DeployablesAnywhere.isEnabled") is True and game.ev("DeployablesAnywhere.isNoLeveling") is True,
          "KEY-021 without the input binding the state still changes, without an error")
    check(game.ev("helpText('DA_TOGGLE_FREE_PLACEMENT')") == "Free placement: off", "KEY-021 and no text is updated")


@test
def texts_in_both_languages():
    en, de = l10n("en"), l10n("de")
    check(set(en) == set(de), f"KEY-030 English and German have the same keys: {set(en) ^ set(de)}")
    src = (ROOT / SCRIPTS[0]).read_text(encoding="utf-8")
    used = set(re.findall(r'"(da_\w+)"', src))
    check(len(used) == 14, f"KEY-030 (the script uses 14 da_ texts) {sorted(used)}")
    check(used <= set(en), f"KEY-030 every da_ text of the script is in the files: {used - set(en)}")
    inputs = {f"input_{a}" for a in HALF} | {f"input_{a}_{i}" for a in FULL for i in (1, 2)}
    check(set(en) == used | inputs, f"KEY-030 the control names and nothing else: {set(en) ^ (used | inputs)}")
    for lang, texts in (("en", en), ("de", de)):
        check(all(v and v.strip() for v in texts.values()), f"KEY-030 no {lang} text is empty")


@test
def english_control_names_and_notes():
    en = l10n("en")
    want = {"input_DA_TOGGLE_FREE_PLACEMENT": "Free placement (construction mode)",
            "input_DA_TOGGLE_NO_LEVELING": "Place without flattening (construction mode)",
            "input_DA_AXIS_NUDGE_FORWARD_1": "Nudge item away from camera",
            "input_DA_AXIS_NUDGE_FORWARD_2": "Nudge item toward camera",
            "input_DA_AXIS_NUDGE_SIDE_1": "Nudge item right", "input_DA_AXIS_NUDGE_SIDE_2": "Nudge item left",
            "input_DA_AXIS_HEIGHT_1": "Raise item (fine)", "input_DA_AXIS_HEIGHT_2": "Lower item (fine)",
            "input_DA_AXIS_ROTATE_1": "Rotate item 1° (+)", "input_DA_AXIS_ROTATE_2": "Rotate item 1° (-)",
            "input_DA_RESET_ADJUST": "Reset nudge, height and rotation"}
    for key, text in want.items():
        check(en.get(key) == text, f"KEY-031 {key} reads {text!r}, got {en.get(key)!r}")
    notes = {"da_noteFree": "free placement", "da_noteNoLeveling": "no flattening", "da_noteLocked": "locked",
             "da_noteHeight": "height %s m", "da_noteRotation": "rotation %s°"}
    for key, text in notes.items():
        check(en.get(key) == text, f"KEY-032 {key} reads {text!r}, got {en.get(key)!r}")
