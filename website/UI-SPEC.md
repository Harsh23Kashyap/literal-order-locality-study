# UI spec: literal order against a conflict budget

## Audience and job

A SAT or MaxSAT researcher, likely one of the paper's authors, with five minutes. The page has one job: show what the paper claimed about literal order inside cardinality encodings, what we reproduced on two development formulas, and why our extension on four held-out formulas came out inconclusive, then let the reader open any of the 60 runs and check it.

## Direction from the research object

The research object is a solver run that either finishes or stops at a conflict cap. In our extension 59 of 60 runs stopped at the 50,000 cap, so the honest picture is a wall: each run is a horizontal rule that grows toward the cap, and all but one end against it. The one finish stops short of the wall and carries the accent. The page looks like a solver log printed on cool grey paper, ruled, with run identifiers in a monospace face.

## Type pairing

- Headings and labels: Trebuchet MS, weight 400 and 600, sentence case.
- Text: Georgia, 17px base, line height 1.6.
- Run identifiers, f levels, seeds and conflict counts: Monaco (Menlo fallback), tabular figures.

All three are system faces on macOS, so the page downloads no fonts.

## Palette with contrast

Light: paper #f4f5f1, raised sheet #ffffff, ink #23282b (13.6:1 on paper), muted ink #50585c (6.6:1), hairline #c9cec9, wall #23282b, accent #079183 (3.6:1 on paper, used only for marks, rules and large text, never body text). Dark: paper #16191a, sheet #1f2426, ink #e6e9e6, muted #a9b1b0, accent #2cc4b0. Exact pairs and kinds are in palette.json and checked by `prt contrast`.

## Spacing

4px base, steps 8, 16, 24, 32, 48, 64. Section top margin 48px, heading bottom margin 8px, sheet padding 24px.

## Layout archetype

Budget-wall sheet. First screen: a left column with the question, the paper's result, our finding with its denominator, the control result and one action, beside the saved example, which is the one finish drawn as a rule that stops short of the wall. Below: the paper half beside our half, each under a heading that names its setting (paper benchmark set; two development formulas at 200,000 conflicts; four held-out formulas at 50,000 conflicts). Then one application view, the formula bench: formula picker, the 15 runs of that formula drawn against the wall (the one measured chart), an evidence sheet for the selected run, a compare picker and an export. Closed disclosures for methods and limits, evidence labels, unrun work, and sources and licences. At 200% and 250% text everything stacks into one column.

## Signature visualisation

The budget wall: per formula, 15 rows ordered by scramble fraction f, each a rule whose length is conflicts over the 50,000 cap. Rules that hit the cap end at a solid wall line; the one finish ends short with an accent cap and its count. A user-started walk-through steps through the five f levels and highlights their rows; it is finite, pausable, stops on hidden tabs, and under reduced motion the button is hidden and all rows show at once.

## Control states

Buttons and selects at least 44px, 3px focus ring in ink, pressed state darkens the sheet one step, selected run row gets a 2px accent left rule plus the word "selected" for non-colour users. Disabled export is never used; the export always has a selected run.

## Motion

Only the walk-through, 900ms per step, 5 steps, no transitions on layout properties.

## Copy tone

Plain declaratives with denominators. Measured numbers come only from claims.json display values. The f grid (0, 0.05, 0.2, 0.5, 1.0) and seed ids (11, 12, 13) are protocol identifiers from PROTOCOL.md and are listed in claims-allow.txt. Per-run locality is shown as a word (low, middle, high third of that formula's 15 runs), not a number, because per-run locality values are not claims.

## References used

1. unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list: decided one accent used once or twice, no uppercase tracked labels, no pills, one chart with one highlight colour.
2. /ui skill design-lead method: decided the token system and the avoid list (no cream plus terracotta, no near-black plus acid accent), so the ground is a cool grey and the accent a green teal.
3. CaDiCaL and kissat log output, as printed in terminal sessions: decided the monospace run identifiers and the ruled, left-aligned rows.
4. The paper's Figure 7 clause coverage plot (read as data, not copied): decided that the one chart should show per-run outcome against a budget rather than a summary bar.
