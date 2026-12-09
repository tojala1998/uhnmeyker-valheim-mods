# Attribution

Stair Corners is a standalone fork of MissingPieces 2.3.2 by BentoG, maintained with VentureValheim/OrianaVenture.

Upstream: https://github.com/OrianaVenture/Valheim-MissingPieces

Input: the user's `Valheim-MissingPieces-main.zip`. Reused content: the `stone_stair_corner` visual mesh, UVs, normals, collider and snap layout. The new inner geometry is constructed from that mesh's measured tread profile and measured UV strips and shading fields from the installed vanilla straight stairs. The included LICENSE is the upstream WTFPL v2 license. New project code is provided under the same license.

Valheim and its runtime materials are owned by their respective rights holders. Game materials and game/dependency DLLs are resolved from the user's installed game/profile and are not redistributed in this package. Original upstream assets may derive from Valheim; the upstream license does not expand rights in third-party game content.

Jotunn, BepInEx, Harmony and Newtonsoft.Json are external dependencies. UnityPy and NumPy are development tools used for extraction and geometry construction; their code is not embedded in the mod DLL.

