# Ideas

## Candidates

1. Per-column control: compress each column alone with its best scheme and compare with COMPASS-D and COMPASS-E at the k picked by the lowest-silhouette rule. Tests whether clustering adds anything beyond columnar layout.
2. Silhouette convention check: count how often the lowest-silhouette k equals the column count, where the code sets the silhouette to 0. Tests whether the selection rule is a property of the data or of that convention.
3. Random grouping with the same k as the chosen k, as an equally informed control for the clustering itself.
4. Add Zstandard and LZ4 (named by the paper as future work) to the scheme set and see whether the COMPASS gain over BASELINE shrinks.
5. Row-block scale check: whether the gain measured on 20,000-record blocks matches the gain on full tables.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: SIBACO, the two-group entropy split that COMPASS cites as its reference 7 and uses as a comparison. The COMPASS paper does not report a per-column control.

## Chosen hypothesis

Candidates 1 and 2 together. Mechanism: the lowest-silhouette rule selects k equal to the column count because the released code assigns a silhouette of 0 there while other k values score above 0, and k equal to the column count is (up to columns K-Means places in the same group) the per-column layout. Prediction: on every evaluated table, per-column best-scheme size is within 2 percent of COMPASS-D's lowest-silhouette size (R_d = per_column / compass_d_lowsil minus 1, with |R_d| under 0.02), and the lowest-silhouette k equals the column count in most blocks. Outcomes that can be told apart: |R_d| under 0.02 on all tables (supported); R_d at least 0.02 on any table (clustering helps, refuted); R_d at most minus 0.02 on some table and no table at or above 0.02 (per-column strictly better). The development slice gave R_d = 0.0039 to 0.0040 on 3 of 3 blocks of one table.
