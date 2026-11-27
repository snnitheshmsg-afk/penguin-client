# Penguin Client (Fabric 26.3 modpack for SKLauncher)

Purple/galaxy PvP + performance pack, based on the mod set of the Crystal Client 26.3 instance.
Window title: **Minecraft Penguin Client**. Press **Right Shift** in game for the Penguin menu.

## What is in it
- **Penguin Client mod** (`mod/`): Right Shift menu (rebindable in Controls) with one button per installed mod
  that has a settings screen, so Sodium, Zoomify, Armor HUD, crosshair, etc. are all configured from one place.
  Also sets the window title and carries the purple/galaxy theme inside the jar (galaxy title-screen panorama, "PENGUIN CLIENT" banner under the Minecraft logo, purple buttons and menu backgrounds). No separate resource pack to enable.
- **Performance**: Sodium, Sodium Extra, Reese's Sodium Options, Lithium, FerriteCore, ModernFix-mVUS,
  ImmediatelyFast, Entity Culling, plus extras that are skipped automatically if they have no 26.3 build yet
  (More Culling, Cull Leaves, Enhanced Block Entities, BadOptimizations, ScalableLux, C2ME, Noisium, Krypton,
  Dynamic FPS, MemoryLeakFix, FastQuit, Smooth Boot, ThreadTweak).
- **PvP (no cheats)**: Client Side Crystals, Anchor Optimizer, TotemCounter, Tier Tagger, uku's Armor HUD,
  Status Effect Timer, Shield Statuses, Shield Fixes, Crosshair Addons, Clearviews, Zoomify, Shulker Box Tooltip,
  Elytra Pitch, AppleSkin, BactroMod, VexBot (practice bot).
- Left out on purpose: Gamma Utils (fullbright), Shield Stun (server-side), Carpet, voice chat, shaders/EMF/ETF,
  FancyMenu/Drippy/Melody, CreamyKeys, Quick Skin, Immersive Hotbar.

## Build it (needs internet, so it runs on GitHub, not on your PC)
1. Make a free GitHub account, create a new repository, and upload everything in this folder
   (including the hidden `.github` folder).
2. Open the repo's **Actions** tab, pick **Build Penguin Client**, press **Run workflow**.
3. When it finishes, download the **PenguinClient** artifact and unzip it. You get `PenguinClient.mrpack`.

## Install in SKLauncher
Create/import an instance from the `.mrpack` file (Fabric, Minecraft 26.3). Launch, then press Right Shift in a world.

## Honest status
The mod code was written against the 26.2 Fabric docs and has NOT been compiled (Fabric, Mojang and Modrinth are
blocked in the environment it was written in). If the "Compile the Penguin Client mod" step fails, send the log
and the exact error lines can be fixed quickly. Likely spots: `client.gui.setScreen`, `KeyMappingHelper`,
`client.getWindow().setTitle`, and the `StringWidget` constructor.
