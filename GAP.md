# Gap

## Demonstrated

COMPASS (Costa et al., Open Research Europe, version 2, 2026) splits a table's columns into k groups with K-Means, either on the column values (COMPASS-D) or on per-column Shannon entropy (COMPASS-E), then compresses each group with whichever of DEFLATE, BZIP2 and LZMA gives the smallest zip. On the 8 largest tables of one environmental monitoring dataset (Envmon, about 1 GB), the paper reports COMPASS at 2 to 18.2 percent of raw size against 4.6 to 23.4 percent for the best single scheme on the whole table (BASELINE), and a gain of 22 to 56 percent over BASELINE and SIBACO. It also reports that the k with the lowest average silhouette is within about 1 percent (mean) of the best k for COMPASS-D and about 0.1 percent for COMPASS-E. Assumptions: k is swept from 2 to the column count, the compressor set is fixed at three zipfile schemes, and sizes come from one run each (the method is deterministic).

## Reproducible here

The size results are. Code (Apache 2.0 per its README) and data (CC BY 4.0) are public, the path is pure Python, and the metric is a byte count, so a laptop gives the same kind of number as the authors' servers. Four of the 8 Zenodo files are under 41 MB and are downloaded; the other four (117 MB to 191 MB) are not. The mapping of the paper's T1 to T8 to file names is not given, so per-table values cannot be matched one to one; the ordering and the size of the gain can. Timing results (Table 1) are out of scope.

## Weakness

1. The paper never compares against compressing each column on its own with the best scheme, which needs no clustering at all. Since k runs up to the column count, the per-column layout is one of the options COMPASS searches, so part or all of the gain over BASELINE may come from columnar layout rather than from clustering.
2. In the released code the silhouette is set to 0 when k equals the column count (COMPASS-D) or when k is at least the column count (COMPASS-E). If every other k has a positive silhouette, the "lowest silhouette" rule then picks k equal to the column count by construction. On the development slice (3 blocks of 20,000 records, 1 table) it picked k = 8 of 8 in 6 of 6 cases.
3. One dataset and three compressors, as the paper itself states.

## Prior work

The paper builds on SIBACO (its reference 7), which splits columns into two groups by an entropy threshold of 3. Columnar storage with per-column compression is standard practice in column stores and Parquet-like formats, but the paper does not include it as a control. No search for later work was run at this depth.

## Outcomes

- Useful: per-column best-scheme compression ties COMPASS-D at its lowest-silhouette k within 2 percent on every evaluated table, which would show the reported gain is explained by columnar layout; or clustering beats per-column by at least 2 percent on some table, which would show where clustering adds value.
- Tie: per-column and COMPASS-D within 2 percent everywhere is itself the hypothesis outcome, not a null.
- Failure: the reproduced BASELINE versus COMPASS ordering does not hold on the evaluation cohort, in which case the comparison has no reference point and is reported as such.
