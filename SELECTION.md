# Paper selection

Speed-first rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate (CPU-only Apple laptop, free pip tools, public data, primary experiment under about 15 minutes per run, so under 30 minutes with its clean rerun). Checked 2026-12-05. Candidate 1 passed, so candidate 2 was not gated in full.

## Candidate 1: COMPASS, a multiple compression approach using attribute-based signatures

- Venue and year: Open Research Europe, version 2 published 8 September 2026 (version 1: 10 February 2025)
- DOI and open-access URL: https://doi.org/10.12688/openreseurope.19247.2 (full text in HTML, CC BY 4.0)
- Authors: Constantinos Costa (Rinnoco Ltd, corresponding), Panos Chrysanthis (Rinnoco Ltd, Limassol), Herodotos Herodotou (Cyprus University of Technology), Marios Costa, Efstathios Stavrakis, Nicolas Nicolaou
- Professor's position: author 2 of 6. Roles listed in the article: conceptualization, formal analysis, resources, software, supervision, validation, writing. Identity check: the article gives ORCID 0000-0001-7189-9816, whose public record names Panos Chrysanthis with employment at the University of Pittsburgh.
- Code: https://github.com/Rinnoco/compass_com at commit 1c42fe9cb632d1ba13c3a0f32b3af1709a62854a, archived at https://doi.org/10.5281/zenodo.14759015. The repository has no LICENSE file. The README states "Apache License, Version 2.0", the Zenodo software record's license field is "apache2.0", and the article's software availability statement says Apache 2.0. Treated as Apache 2.0; the plan is to reimplement the mechanism and keep the upstream clone in private/ regardless.
- Data: Envmon dataset, https://doi.org/10.5281/zenodo.14751777, CC BY 4.0 (Zenodo license field "cc-by-4.0"). 8 CSV files, 27.4 MB to 191.3 MB each, about 713 MB in total; files over 100 MB go to the shared cache.
- Feasibility gate:
  - Authorship: pass (see above).
  - Access: pass (CC BY 4.0 full text).
  - Artifact: pass. The reproduced path is pure Python (pandas, scipy, scikit-learn, standard-library zipfile with DEFLATE, BZIP2, LZMA). The optional C++ entropy helper is not on the path used by compass_main.py.
  - Data: pass (public, CC BY 4.0).
  - Compute fit: pass with a scale limit. The primary result is compressed size as a percentage of raw size (Figure 2), which is deterministic and not a timing study. A full COMPASS-D sweep runs k from 2 to the column count and compresses every cluster with 3 schemes, so the run starts with the smallest tables (27 MB to 40 MB) or a fixed row prefix; estimated under 15 minutes per run on that slice, not yet measured.
  - Scale: the effect is a size ratio per table, so it should show on a row slice; that assumption is checked against the paper's values for the same table before any extension.
- Substance scores: scientific value 18 of 30 (simple method, one dataset); centrality 18 of 25 (co-author and supervisor on a data management storage paper, but not first author); headroom 16 of 20 (one dataset, three compressors, and a counterintuitive "lowest silhouette" rule for choosing k that can be tested directly); scale invariance 12 of 15; application and fit 8 of 10. Total 72 of 100.

## Candidate 2: ADVisE, adaptive diversified visual exploration for time series data

- Venue and year: IEEE Access, 2025
- DOI and open-access URL: https://doi.org/10.1109/ACCESS.2025.3647128 (CC BY per OpenAlex)
- Authors: Heba Helal (United Arab Emirates University), Mohamed A. Sharaf (United Arab Emirates University), Panos K. Chrysanthis (University of Pittsburgh); author 3 of 3
- Code and data: not checked.
- Feasibility gate: not run, because candidate 1 passed first. Its headline result is a computational saving, which risks being a wall-clock timing study.
- Substance scores: not scored.

## Chosen paper

Chosen paper: COMPASS (Open Research Europe, 2026, version 2), https://doi.org/10.12688/openreseurope.19247.2. It is the first candidate that passed the gate. It has licensed code and data, a deterministic size metric, and a standard-library and scikit-learn code path.
