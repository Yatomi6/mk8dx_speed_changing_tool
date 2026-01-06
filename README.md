MK8D Performance.bin Speed Patcher
=================================

This repo contains a small Python tool to patch the speed tables inside
`Performance.bin` for Mario Kart 8 Deluxe.

What the script does
--------------------
`patch_performance_speed.py` modifies ONLY the four terrain speed sections:

- PRSL (Ground)
- PRSW (Water)
- PRSA (Anti-Gravity)
- PRSG (Glider)

Each section is a list of floats (21 rows * 2 columns):
- column 1 = No Coins
- column 2 = 10 Coins

The script has two modes:

1) scale mode
   - multiply every float in those sections by a factor
   - use `--factor` directly, or `--cc` to compute the factor

2) replace mode
   - replace a specific value by a new value (exact float match)
   - use `--target` + `--value`

How to map a value to a CC class
--------------------------------
`Performance.bin` stores base speed tables (think of them as 150cc).
The game applies a CC multiplier elsewhere.

To decide which values correspond to a CC:

- Choose a reference CC and factor.
  Example (common community assumption for MK8D):
  200cc ~= 1.15 * 150cc.

- Use linear scaling from that reference:
  factor(cc) = ref_factor * (cc / ref_cc)

So if ref_cc = 200 and ref_factor = 1.15:
  factor(300) = 1.15 * (300 / 200) = 1.725

Then each base value is multiplied by that factor.

NOTE: If you load a modded file and select 200cc in game, the game applies
its own 200cc multiplier again. To get the exact speed from the file, select
150cc in game.

Examples
--------
Scale all four sections by a factor (direct):

  python patch_performance_speed.py "Performance.bin" --factor 1.15 --output "Performance_200cc.bin"

Scale by CC using the reference rule (200cc = 1.15x):

  python patch_performance_speed.py "Performance.bin" --cc 300 --ref-cc 200 --ref-factor 1.15 --output "Performance_300cc.bin"

Replace a specific value in those sections:

  python patch_performance_speed.py "Performance.bin" --target 7.5 --value 9.0 --output "Performance_custom.bin"

Notes
-----
- Use the real `Performance.bin` that the game loads (dump or mod loader path),
  not a copy from a different base, otherwise results will differ.
- Only the four speed tables are edited; all other sections remain untouched.
