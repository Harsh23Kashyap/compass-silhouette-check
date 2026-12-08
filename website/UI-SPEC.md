# UI spec: COMPASS column grouping study

## Audience and job

Readers who know storage or compression and want to know, in one visit, whether grouping columns by K-Means (COMPASS) packs a sensor table smaller than packing each column on its own. The page's single job: show the per-column control next to the paper's method, and let a visitor open any of the 12 saved blocks and see the bytes for themselves.

## Direction

- Product: a reproduction record of one compression paper plus a bench for its 12 saved blocks.
- Character: exact, quiet, a little mechanical.
- World: a field data logger and the shipping manifest of what got packed into which archive. Brushed aluminium greys, a brass tag for the one rung that matters.
- Moment: the k ladder in the bench, and the R_d interval chart.
- Signature: the k ladder. One rung per k from 2 to the column count; rung length is the packed size; the rung where the lowest-silhouette rule stops is brass; a hairline marks the per-column size. It is drawn from the sweep the run saved, so it shows the research object itself: how size changes as k grows and where the rule lands.

## Type

System sans (Avenir Next, then Segoe UI, then system-ui) for text, ui-monospace with tabular figures for every byte count, k and R_d. No web font fetch. Sizes 14, 16, 20, 25, 31 px on a 1.25 scale, weights 400 and 500. Sentence case labels.

## Palette

One neutral ramp tinted slightly green-grey (aluminium), accent brass #b8860b used for the lowest-silhouette rung, the cut_ws interval and the primary button border only. Brass as text on light uses the ink shade #7a5900. All pairs are in palette.json and checked with `prt contrast`.

## Spacing

4 px grid: 4, 8, 12, 16, 24, 32, 48. Cards 20 px padding, page edges 24 px, sections 48 px apart.

## Layout archetype

Packing-manifest split. First screen: question, the paper's reported ordering, our per-column result with its denominator and the control, and one saved block's ladder with a single "Open the bench" action. Below: the paper half and our half side by side under headings that name their own setting (the paper's full tables; our 20,000-record blocks). Then the block bench: table switch, block list, evidence manifest, compare picker, k step-through and export, around one measured chart. Closed disclosures last: methods, limits, evidence, sources and licenses.

## Control states

Buttons and the block list: idle (hairline), hover (surface step, only on hover-capable pointers), focus (3 px outline in text color), pressed (aria-pressed with brass left rule), disabled (muted text, no pointer). Loading uses aria-busy on the status line; the error state explains and shows Retry.

## Motion

Only the k step-through moves: user started, one rung per 600 ms, stops at the last k, pauses on hidden tabs, and under reduced motion jumps straight to the last rung with the play button hidden.

## Copy tone

Plain statements with denominators. No exclamation marks, no hype. Every number in static text comes from claims.json; bench numbers come from data.json, which build/project_data.py projects from validated run blocks and build/check_projection.py compares back field by field. The dataset is numeric sensor readings, so there is no scraped or generated text to redact.

## References used

1. unslop signs list (Damir Sokolovsky, CC BY 4.0): kept chrome neutral, one accent, no uppercase tracked labels.
2. The paper's Figure 2 grouped bars: informed showing BASELINE, SIBACO and COMPASS as percent of raw in the evidence manifest, in the same order.
3. Shipping manifests and data logger front panels: informed the label/value manifest layout and the brass tag.
4. Forest and interval plots from clinical reporting: informed the R_d chart, one dot and one 95 percent interval per table against a dashed 0.02 margin.
