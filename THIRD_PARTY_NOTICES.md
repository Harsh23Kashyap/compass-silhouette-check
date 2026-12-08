# Third-party notices

- unslop by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its signs list guided the website design review in website/UNSLOP_REVIEW.md. No unslop text or code ships in the site.
- COMPASS code, https://github.com/Rinnoco/compass_com at commit 1c42fe9, Apache License 2.0 as stated in its README. It was read to reimplement the method; no upstream file is copied into public files.
- Envmon dataset, Zenodo record 14751777, CC BY 4.0. The site shows byte counts measured on it, not the data itself.
- Site build tools: Vite and TypeScript (MIT and Apache 2.0, installed through npm, not shipped in dist beyond the bundled output).
- Python packages: numpy, pandas, scipy and scikit-learn (BSD-3-Clause) and pytest (MIT), pinned in environment/uv.lock and installed by uv, not copied into the package.
