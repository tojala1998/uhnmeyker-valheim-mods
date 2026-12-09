# Changelog

## 1.0.4 — Minor Fix

- Adjusted the in-game description to use an en dash (–) instead of an em dash (—), matching Valheim's other improvement descriptions.

## 1.0.3 — Documentation Update

- Removed Deep North crafting material spoilers from the changelog.
- Refined the README's collapsible crafting recipe section to hide both materials and locations.

## 1.0.2 — Documentation Update

- Added a collapsible spoiler section to the README's crafting recipe, hiding Deep North materials until readers choose to reveal them. I later realized I could update the README directly on Hexium, lol.

## 1.0.1 — Minor Fix

- Corrected the in-game description formatting to use an em dash (—), consistent with vanilla crafting-station improvements.
- Updated the mod description to improve discoverability when searching for "Black Forge Level 7," "Black Forge upgrade," and "Black Forge improvement."

## 1.0.0 — Full Release

Jötunn's Bellows reaches its first full release, providing a lore-friendly solution to the missing Black Forge level 7 improvement in Valheim 1.0.

- Updated the Hammer's Crafting menu ordering so Jötunn's Bellows appears immediately after the Level 6 Black Forge improvement.
- Finalized integration with Valheim's native `StationExtension` system, allowing the bellows to increase a nearby Black Forge by one level.
- Preserved the original custom model, pixel-style textures, build icon, and pumping animation.
- Retained the original Deep North crafting recipe, designed to fit naturally into late-game progression.
- Prevented duplicate bellows from stacking additional station levels.
- Preserved vanilla equipment statistics, crafting costs, and upgrade requirements.
- Incorporated fixes and improvements from the alpha testing releases.

## 0.1.1 — Alpha: First Functional Build

- Resolved a critical texture-loading error that prevented the bellows from registering correctly.
- Corrected Unity's RGBA32 texture initialization to load embedded textures without requiring mipmap data.
- Successfully registered the custom bellows model using Valheim's native station-extension system.
- Confirmed that Jötunn's Bellows appears in the Hammer's Crafting menu and can be placed in-game.
- Confirmed successful registration of all four Deep North crafting materials.
- Retained the original crafting recipe and intended station-upgrade functionality.

## 0.1.0 — Initial Alpha Release

- Introduced the initial implementation of **Jötunn's Bellows**, a Deep North-themed Black Forge improvement designed to unlock level 7.
- Created an original low-poly model with custom textures and a dedicated build icon.
- Implemented a pumping animation and native crafting-station extension integration.
- Established the original four-material Deep North crafting recipe.
- Preserved vanilla equipment statistics and upgrade requirements.

**Known issue:** An embedded texture-loading error prevented the bellows from completing registration, making the initial alpha release nonfunctional. This issue was resolved in version 0.1.1.