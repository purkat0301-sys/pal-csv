# How pal-csv was checked

The check is ordinary comparison of centimetre and kilogram values, recomputed with `Decimal`.

- The defaults are 180 cm and 1,000 kg. A unit test requires those constants. They are common warehouse planning figures, not a legal pallet rating.
- `examples/pallets-clean.csv` has a 160 cm / 800 kg pallet and a 180 cm / 1,000 kg pallet, both at or under the defaults. CI requires a clean report.
- `examples/pallets.csv` has a 200 cm height, a 1,200 kg weight, an empty height and a non-numeric weight. The unit tests require those four codes, and CI diffs the full output.

This is not a test against a live warehouse system.
