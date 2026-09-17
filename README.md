# ViaLater

> Still playing on your favorite older client version to join a newer server? You'll update later.

When you join a newer server using **ViaBackwards**, brand-new mobs usually get downgraded into generic vanilla stand-ins. **ViaLater** fixes the illusion—using ETF and EMF to swap those placeholders for authentic models, textures, and sounds right on your client.

---

## What's included

* **Nautilus & zombie nautilus** — Custom 3D models, including baby variants (replaces squids & glow squids).
* **Happy ghasts & ghastlings** — Authentic textures, baby scaling, and custom audio.
* **Sulfur cubes** — Full textures and custom squishy sound effects (replaces slimes).
* **Copper chests** — Textures for every oxidation stage (base, exposed, weathered, oxidized) on both single and double chests.
* **Sulfur Caves blocks (CTM)** — In the `sulfur_caves` biome, naturally generating terrain blocks are dynamically reskinned:
  * `sandstone` → **`sulfur`**
  * `granite` → **`cinnabar`**
  * `end_stone` → **`potent_sulfur`**
  * `pointed_dripstone` → **`sulfur_spike`**

---

## Quick setup

### 1. Client requirements (your game)
You need custom model, texture, and/or connected texture support enabled:
* **[Entity Texture Features (ETF)](https://modrinth.com/mod/entitytexturefeatures)** — required for custom entity textures.
* **[Entity Model Features (EMF)](https://modrinth.com/mod/entity-model-features)** — required for custom 3D mob models.
* *(Optional)* **[Entity Sound Features (ESF)](https://modrinth.com/mod/esf)** — for custom mob audio effects.
* *(Optional)* **[Continuity](https://modrinth.com/mod/continuity)** — required for biome-dependent block reskinning (CTM). *(Note: Block reskinning has only been tested in Continuity so far, should work on most CTM-compatible mods like Fusion, Optifine, etc.).*

*(Note: Most entity features rely on ETF and EMF properties and are not fully OptiFine compatible, so results will be unexpected if using OptiFine.)*

### 2. Install the pack
Here's how to install if you don't use a launcher like CurseForge or Prism:
1. Download the latest release `.zip` from the Releases page.
2. Drop the `.zip` into your `.minecraft/resourcepacks/` folder.
3. Enable **ViaLater** in your in-game Resource Packs menu.

### 3. Server requirements
The server you connect to must be running:
* **[ViaBackwards](https://github.com/ViaVersion/ViaBackwards)** `5.11.1-SNAPSHOT` (or newer)
* **[ViaVersion](https://modrinth.com/plugin/viaversion)** (latest compatible build)

---

## Version compatibility

* **Tested & working:** `1.21.5`
* **Roadmap goal:** Expanding compatibility down to `1.20.1`

---

## How it works

ViaBackwards translates newer mobs into older equivalents so your client doesn't crash, but it also sends translation tags (`vb.entity.*`) and scale data over the network. 

ViaLater reads those hidden tags through ETF/EMF rules and swaps in the proper models and textures on the fly. You see the actual new mob instead of a placeholder.

---

## Credits & attribution

* **[Mojang Studios](https://minecraft.net)** — Base models, textures, and sound effects.
* **[Traben](https://modrinth.com/user/Traben)** — Creator of Entity Texture Features (ETF) & Entity Model Features (EMF).
* **[Ewan Howell](https://ewanhowell.com)** — CEM Template Loader for Blockbench.
* **[ViaVersion & ViaBackwards Teams](https://github.com/ViaVersion)** — The protocol translation tools that make cross-version play possible.
* **Bangetto** — Development and support with ViaBackwards-Plus.

---

## License

* **Configs & logic:** Licensed under [GNU LGPLv3](https://www.gnu.org/licenses/lgpl-3.0.html).
* **Assets:** Mojang base assets belong to Mojang Studios. See [Credits.txt](Credits.txt) for full attribution.
