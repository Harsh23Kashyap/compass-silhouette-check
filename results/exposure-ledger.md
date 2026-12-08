# Exposure ledger

What data was looked at before the seal, so the evaluation cohort stays unseen.

| Date | Data | Records | Purpose |
|---|---|---|---|
| 2026-12-05 | First 600 bytes of measurements_dust.csv | about 6 | Format check (header, quoted newline in the name field) |
| 2026-12-05 | Shape (record and column counts) of the 4 downloaded files | all, counts only | Block planning |
| 2026-12-05 | measurements_oil_detectors.csv records 0 to 59,999 (blocks 0, 1, 2) | 60,000 | Development baseline and discriminating-power check |

No size, entropy or clustering result has been computed on oil_detectors blocks 3 to 5 or on any block of cut_ws, dust or airquality.
