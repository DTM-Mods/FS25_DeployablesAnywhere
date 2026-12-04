<p align="center">
  <a href="https://github.com/DTM-Mods"><img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/dtm-header.jpg" alt="DTM Mods by PropaineX & Fennell" width="100%"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/icons/FS25_DeployablesAnywhere.png" alt="Deployables Anywhere icon" width="128">
</p>

<h1 align="center">Deployables Anywhere</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Farming%20Simulator-25-2E6B4F" alt="Farming Simulator 25">
  <a href="https://github.com/DTM-Mods/FS25_DeployablesAnywhere/releases/latest"><img src="https://img.shields.io/github/v/release/DTM-Mods/FS25_DeployablesAnywhere?label=version&color=D9A441" alt="Latest version"></a>
  <img src="https://img.shields.io/badge/multiplayer-supported-2E6B4F" alt="Multiplayer supported">
  <a href="https://github.com/DTM-Mods"><img src="https://img.shields.io/badge/DTM-Mods-143326" alt="DTM Mods"></a>
</p>

<p align="center">
  <b>Place buildings, decorations, fences and trees where the game says they can't go, skip the ground flattening, and position items to the centimeter.</b>
</p>

<p align="center">
  <a href="https://github.com/DTM-Mods/FS25_DeployablesAnywhere/releases/latest"><img src="https://img.shields.io/badge/Download-latest%20release-D9A441?style=for-the-badge&logo=github&logoColor=143326&labelColor=E9C77A" alt="Download the latest release"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/features.jpg" alt="Features" width="100%">
</p>

### Free placement (Ctrl+Shift+P)

Off by default, so nothing changes by accident. In construction mode, pick an item and press **Ctrl+Shift+P**; the F1 help shows whether it is on. While it is on, these checks are skipped:

- land you do not own
- overlap with other objects
- restricted, shop and spawn areas
- water
- the item's own "cannot be placed here" check
- blocked terrain leveling (the item is placed without flattening the ground)

The price at the cursor names the check that is skipped, for example *"(free placement: Land is not owned by you)"*.

Still checked: money, building slots, your farm's build permission, and items that cannot be bought.

### Precise positioning (buildings and decorations)

| Keys | What it does |
| --- | --- |
| Ctrl+Shift+G | Place without flattening the ground (no leveling cost). Items on slopes keep the natural terrain. |
| Ctrl+Shift+Arrow keys | Nudge the item 10 cm away from/toward the camera or left/right. The first nudge locks the item in place, so the mouse no longer moves it. |
| Ctrl+Shift+PageUp / PageDown | Raise or lower 5 cm, without limit. Raised or lowered items are placed without flattening. |
| Ctrl+Shift+Comma / Period | Rotate 1°. |
| Ctrl+Shift+Backspace | Reset nudge, height and rotation. |

Hold a key to repeat. Everything resets when you pick another item or leave construction mode. The keys can be changed in **Settings > Controls**.

### Selling

Your farm's buildings, decorations and fences can always be sold in construction mode (demolition mode, **B**), also on land you do not own. No key needed. Items of other farms and of the map cannot be sold. Removed fence segments and panels are refunded at what they cost to build; the base game pays nothing back for fences.

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/installation.jpg" alt="Installation" width="100%">
</p>

Put `FS25_DeployablesAnywhere.zip` in `Documents/My Games/FarmingSimulator2025/mods`. In multiplayer, install it on the server and on every player's game.

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/patch-notes.jpg" alt="Patch notes" width="100%">
</p>

### 1.1.2.7

- Fixed: when the map was closed with demolition mode still open, the mod's selling change on your placeables wasn't undone.

### 1.1.2.6

- Fixed: after a host loaded a second savegame without restarting the game, removed fence segments were refunded twice.
- Fixed: a placeable bought right after leaving and reopening construction mode could still skip the ground flattening.

### 1.1.2.5

- Description in GIANTS' ModHub layout (category, price, upkeep or hotkeys at the top).
- New mod icon in the ModHub standard.

### 1.1.2.4

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

### 1.1.2.3

- Meets the GIANTS ModHub checks (TestRunner): textures, icon and modDesc brought up to date.
- Errors are no longer hidden: they show in the log.

### 1.1.2.2

- The author now shows as **DTM Mods, Fennell** in the mod list.

### 1.1.2.1

- New mod icon in the DTM Mods style. Nothing else changed.

### 1.1.2.0

- First release on GitHub.

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/license.jpg" alt="License" width="100%">
</p>

MIT, see [LICENSE](LICENSE).

---

<p align="center">
  <a href="https://github.com/DTM-Mods"><img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/dtm-intro.gif" alt="DTM Mods by PropaineX & Fennell" width="420"></a><br>
  <sub>Part of <a href="https://github.com/DTM-Mods">DTM Mods</a> (Designed To Manage) by PropaineX & Fennell</sub><br><br>
  <a href="https://ko-fi.com/dtmmods"><img src="https://img.shields.io/badge/Ko--fi-support%20DTM%20Mods-1F4D3A?logo=kofi&logoColor=F4F1E8" alt="Support DTM Mods on Ko-fi"></a>
  <a href="https://www.paypal.com/donate/?business=dtmmods%40gmail.com&amp;no_recurring=0&amp;item_name=DTM+Mods&amp;currency_code=USD"><img src="https://img.shields.io/badge/PayPal-donate-1F4D3A?logo=paypal&logoColor=F4F1E8" alt="Donate to DTM Mods with PayPal"></a><br>
  <a href="https://www.youtube.com/@DTMMods"><img src="https://img.shields.io/badge/YouTube-videos-1F4D3A?logo=youtube&logoColor=F4F1E8" alt="DTM Mods on YouTube"></a>
  <a href="https://dtmmods.itch.io"><img src="https://img.shields.io/badge/itch.io-our%20mods-1F4D3A?logo=itchdotio&logoColor=F4F1E8" alt="DTM Mods on itch.io"></a>
  <a href="https://www.kingmods.net/en/profile/dtmmods"><img src="https://img.shields.io/badge/KingMods-our%20mods-1F4D3A" alt="DTM Mods on KingMods"></a>
</p>