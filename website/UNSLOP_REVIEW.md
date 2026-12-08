# Unslop review

Checked against the unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) on 3 screenshots from the QA run of 2026-12-05: desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Signs found and fixed

- Chart: table labels on the R_d chart were cut off at the left ("rquality", "detectors"). The label column was widened from 130 to 190 px.
- Copy: body paragraphs hyphenated mid-word ("re-ports", "earli-er") from the base stylesheet. Hyphenation is now off for paragraphs and captions.
- Honesty of the visual: the k ladder bars start near the smallest size, not at zero, which made small differences look large. The caption now says so.
- Enlarged text (from the first QA run): the status line, headings in the two halves and a source link squeezed into narrow columns at 250 percent, and the page scrolled sideways by 3 px. Fixed by pixel page and card padding on narrow screens and by letting links wrap.
- Layout shift (from the first QA run): Lighthouse measured CLS 0.17 (mobile) and 0.12 (desktop) because the page appeared under the loading line and pushed the footer. The loading line now sits out of flow and the footer appears with the page.

## Signs checked and absent

No gradients, glows, blobs, glass cards, emoji, sparkle icons, pill badges, uppercase tracked labels, headings above weight 500, exclamation marks or hype words. One accent (brass) appears only on the lowest-silhouette rung, the 48-column table's interval, the primary button borders and the selected chip.

## Left as is

- SVG chart text keeps its pixel size when the page text is enlarged, so at 250 percent the ladder labels read small next to the body text. The values are repeated as text in the evidence manifest and the k readout.
- The paper half is shorter than our half on desktop, leaving space below it.

## QA

Run 1: 36 of 41 passed. Run 2: 40 of 41 passed. Run 3: 41 of 41 passed. Run 4, after one heading was reworded so the number scan reads 20,000 whole: 41 of 41 passed (qa/qa-report.json). Earlier reports are in qa/history/.
