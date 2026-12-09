# Stair Corners

Finish your stairways with matching inner and outer corners for **Stone, Black Marble and Grausten**.

Stair Corners is a standalone fork of MissingPieces that adds exactly six building pieces. MissingPieces is not required.

## Pieces

| Material | Added pieces | Cost per piece |
| --- | --- | --- |
| Stone | Stone Stair Inner Corner / Stone Stair Outer Corner | 6 Stone |
| Black Marble | Black Marble Stair Inner Corner / Black Marble Stair Outer Corner | 6 Black Marble |
| Grausten | Grausten Stair Inner Corner / Grausten Stair Outer Corner | 6 Grausten |

Find each pair immediately after its vanilla stairs in **Hammer > Building**, with the inner corner first. The pieces also appear under Stairs and their material filters. All require a Stonecutter.

## Features

- Eight treads with a nominal 2 m footprint and 1 m rise.
- Matching material variants, custom snapping and corner-shaped collision.
- Health, support type, damage resistance and building requirements inherited from the corresponding vanilla stairs.
- Full material refunds when dismantled.
- Distinct Hammer icons for inner and outer corners, with clearer stone icon framing.
- English piece names.

## Installation

Install with a Thunderstore-compatible mod manager. Required dependencies are BepInExPack Valheim, Jotunn and JsonDotNET; the package declares the required versions.

For manual installation, extract `BepInEx/plugins/StairCorners/StairCorners.dll` into your Valheim profile's matching folder. Install the dependencies separately.

When upgrading from a local test build, replace the old Stair Corners DLL. Keep only one copy. Existing Stair Corners placements retain their prefab identifiers.

## Multiplayer and compatibility

Install Stair Corners and its dependencies on **the server and every client**, using the same Stair Corners version. Version matching is enforced through Jotunn. Dedicated-server and multiplayer synchronization have not yet been verified in a live session.

MissingPieces can remain installed, but Stair Corners does not replace or migrate its existing pieces. Other Hammer menu mods may change the final ordering.

## Configuration and limitations

There are no configuration options. Recipes and ordering are fixed.

Corner-shaped snow overlays are not included. Damage states use vanilla materials but retain the corner shape; Black Marble has no custom crumbled geometry.

## Credits

Based on **MissingPieces** by BentoG, maintained with VentureValheim/OrianaVenture. The outer corner is adapted from its stone stair corner; the inner corner is newly constructed to match the stair profile.

[Original MissingPieces project](https://github.com/OrianaVenture/Valheim-MissingPieces)

See `LICENSE` and `THIRD_PARTY_NOTICES.md` for attribution and licensing.
