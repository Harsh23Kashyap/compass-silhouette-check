# Substance

## What an expert learns

On 3 of 4 Envmon tables (8 to 15 columns) COMPASS-D at the lowest-silhouette k ties plain per-column best-scheme compression (R_d 0.0012 to 0.0032), because the rule picks k equal to the column count on 11 of 12 blocks, while on the 48-column table clustering still saves 4.7 percent.

## Strongest objection

The runs use 20,000-record blocks from 4 of the 8 files, not full tables, so the per-column tie may not hold at the scale the paper evaluates. Only 1 table has many columns, and it alone decides the verdict. The reason COMPASS-D beats per-column at k = 48 (possibly K-Means merging columns with identical features) was not checked.

## Auditor verdict

Accept, with one correction required before release. The 11 claims trace to saved evidence and recompute (see AUDIT.md). The mechanism sentence on the site (website/index.html: "the rule lands on one group per column, which is the per-column layout") does not match the saved block files: at the lowest-silhouette k, K-Means formed fewer groups than k on 10 of 12 blocks (cut_ws 45, 40 and 44 groups at k = 48; airquality 12, 14 and 10 at k = 15; oil_detectors 5 or 6 at k = 7 or 8; dust 8 at k = 12 on 1 of 3 blocks). The question the Strongest objection calls unchecked is answered by the `n_groups` field already in results/run1/blocks. The Frontend engineer (stage 15) must reword the site sentence and the Writer (stages 12 and 13) may cite these counts where FINDINGS.md and BRIEFING.md say the merge was not checked; no rerun is needed.
