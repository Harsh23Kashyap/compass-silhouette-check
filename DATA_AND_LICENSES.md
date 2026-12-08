# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this package | MIT (LICENSE) | yes |
| COMPASS paper, version 2 | https://doi.org/10.12688/openreseurope.19247.2 | CC BY 4.0 | no; cited only |
| COMPASS code, commit 1c42fe9cb632d1ba13c3a0f32b3af1709a62854a | https://github.com/Rinnoco/compass_com | Apache 2.0 as stated in its README and in Zenodo record 14759015; the repository has no LICENSE file | no; read to reimplement, no file copied |
| Envmon dataset, 4 of 8 CSV files | https://doi.org/10.5281/zenodo.14751777 | CC BY 4.0 | no; downloaded to a shared cache outside the package (sha256 in FEASIBILITY.md) |
| Results derived from Envmon (results/, website/dist/data.json) | this package | CC BY 4.0, attributing the Envmon dataset | yes; byte counts and ratios, no data rows |
| Python packages (numpy, pandas, scipy, scikit-learn, pytest) | PyPI, pinned in environment/uv.lock | BSD-3-Clause and MIT | no; installed by uv |
| Site build tools (Vite, TypeScript) | npm, pinned in website/package-lock.json | MIT, Apache 2.0, BSD-3-Clause and ISC (per website/package-lock.json) | no; installed by npm |

The 4 Envmon files over 100 MB were not downloaded.
