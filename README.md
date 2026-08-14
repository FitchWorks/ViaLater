# ViaLater ⏳

> **Emulating future mobs and features for past clients (EMF/ETF).**  
> *Because we're fashionably late.*

**ViaLater** is a modular Minecraft Java Edition resource pack designed to provide visual, auditory, and custom entity model emulation for newer game features when playing on older client versions using [ViaBackwards](https://github.com/ViaVersion/ViaBackwards) alongside [Entity Texture Features (ETF)](https://modrinth.com/mod/entity-texture-features) and [Entity Model Features (EMF)](https://modrinth.com/mod/entity-model-features).

---

## 🎯 Features & Backports

ViaLater uses Minecraft's cascading resource pack overlay system (`pack.mcmeta`) to automatically apply version-appropriate assets depending on your client version:

* **26.1 & Below (`backport_to_26_1`)**:
  * Complete **Sulfur Cube** audio backport (ambient, jumps, squishes, hits, death).
  * Custom Slime ETF variants and particle overrides (`sulfur_cube_goo`).
* **1.21.9 & Below (`backport_to_1_21_9`)**:
  * **Baby Squid & Glow Squid** CEM models (`squid_baby.jem`).
  * Custom baby squid ETF skin textures and property definitions.
* **1.21.5 & Below (`backport_to_1_21_5`)**:
  * **Happy Ghast & Ghastling** ETF texture backport (`ghast2.png` – `ghast4.png`).
  * Sound and ambient backports.

---

## 📦 Requirements

To take full advantage of ViaLater's entity model and texture emulation:
1. **[Fabric Loader](https://fabricmc.net/)** or **[NeoForge](https://neoforged.net/)**
2. **[Entity Model Features (EMF)](https://modrinth.com/mod/entity-model-features)**
3. **[Entity Texture Features (ETF)](https://modrinth.com/mod/entity-texture-features)**
4. *(Optional)* **[Entity Sound Features (ESF)](https://modrinth.com/mod/entity-sound-features)** or audio companion packs for extended sound variant support.

---

## ⚙️ How It Works

1. **Protocol Backporting**: ViaBackwards maps newer entities and mobs into older vanilla equivalents (e.g., Happy Ghasts to Ghasts with scale modifiers, baby squids with attribute scales).
2. **Client-Side Model & Texture Matching**: ETF and EMF evaluate entity metadata, translation keys (`vb.entity.*`), and attribute scales (`minecraft:scale`) to dynamically render the authentic model and textures on older clients.

---

## 📜 Credits & Attribution

* **Mojang Studios**: Original Minecraft assets, base models, and sound effects.
* **Traben**: Author of Entity Texture Features (ETF) and Entity Model Features (EMF).
* **Ewan Howell**: CEM models created using the CEM Template Loader Blockbench plugin.
* **ViaVersion & ViaBackwards Teams**: Protocol backporting tools.

---

## 📄 License

* **Configurations & Logic**: Licensed under the [GNU Lesser General Public License v3.0](https://www.gnu.org/licenses/lgpl-3.0.html).
* **Textures & Models**: Personal and gameplay usage in Minecraft Java Edition. See `Credits.txt` for upstream asset attributions.
