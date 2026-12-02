# Specs

What Deployables Anywhere must do, as numbered requirements. The offline tests in `tests/` name the IDs they check
(`python tests/run_all.py`); `spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github,
`ci/README.md`, section "Specs"), and the CI build runs it with `spec-check: strict`.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**FREE-012**~~ Retired in 1.2.0.0, replaced by FREE-031.`); its number is never used again.

| File | Area | IDs |
|------|------|-----|
| [free-placement.md](free-placement.md) | Free placement: which checks are skipped and which stay, placeables, fences, the cursor note | `FREE-` |
| [positioning.md](positioning.md) | Placing without flattening, nudge, height, rotation, key repeat and reset | `POS-` |
| [keys.md](keys.md) | The seven actions, their default keys, when they are registered, the help texts and the l10n texts | `KEY-` |
| [selling.md](selling.md) | Selling your farm's items on any land, the server's sell request, fence refunds | `SELL-` |
| [package.md](package.md) | modDesc, shipped files, installing the hooks, cleaning up after a call, construction mode closing, map unload | `PKG-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, meter; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
