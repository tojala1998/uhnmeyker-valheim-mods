> Historical notes written during development of the 0.1.4 test build. The published release is 1.0.0; see the main README.md and CHANGELOG.md.

# Jötunn’s Focus — development test build

Adds an original tall runic worktable as a Galdr Table improvement, with a suspended frost-lit crystal and gentle idle motion.

“Galdr Table improvement – This crystal draws magic into a fine point. The rest requires a steady hand.”

Requires Valheim 1.0.20 and BepInEx 5. Standalone: no Jötunn library or Bellows plugin dependency.
Find it in Hammer > Crafting, immediately after Standing Loom once its materials are known. It adds one station level; a fully improved level-5 table reaches level 6. Duplicate Focus pieces do not add further levels. Keep the piece within 4 metres of the table.

## Test installation

Extract the test archive into a separate mod profile’s game directory, so the DLL lands in `BepInEx/plugins/JotunnsFocus/`. Install the same build on all participating clients and the server. Back up the test world before placing custom pieces. Removing the plugin can remove those pieces from saves subsequently loaded without it.

This is development version 0.1.4, not a public release. Compilation and offline asset/code checks passed. The user confirmed the 0.1.1 runtime works in game and approved the later table model's appearance and revised recipe display. The corrected description needs an in-game visual check; remaining resource recovery, placement, persistence and multiplayer checks are documented in VALIDATION.md. Initial public release 1.0.0 is reserved until validation is complete.

Recipe details and technical evidence are kept in BUILD.md and Validation/ to keep this page spoiler-safe.
