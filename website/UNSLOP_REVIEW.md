# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), checked group by group against three screenshots from the QA run on 2026-12-01: qa/screenshots/desktop-home.png, phone-text-250.png and tablet-text-200.png (cropped to the first screens).

## Signs found and fixed

- Spacing, enlarged text: at 250% text on a 390 px phone the page was 458 px wide and four headings were squeezed into a column under four characters wide. Cause: fixed rem body and card padding plus large rem headings with long words such as "cardinality". Fix: body and card padding capped at 4vw, h1 capped at 13vw and h2 at 11vw. QA after the fix: 0 overflow, 0 squeezed.
- A hidden h2 ("The paper and our study") was flagged as squeezed text; replaced by an aria-label on the section.
- Layout shift: desktop Lighthouse CLS was 0.188 because the footer moved when the results loaded. Fix: main holds a minimum of one screen height. CLS after the fix: 0 on desktop and mobile.
- Leftover status line: "Saved results loaded" stayed on screen above the title after loading. It is now visually hidden once the data loads and reads "Data loaded" to screen readers.

## Signs checked and not present

- Surfaces and color: one neutral surface and white sheets with hairlines; no gradients, glows or blobs. The accent appears on the one finished run (the saved example rule, its bench rule and the selected row) and on link underlines.
- Icons: none used.
- Copy: no greetings, exclamation marks, hype words or placeholder data; every number comes from claims.json or the validated runs.
- Charts: one chart, neutral rules for the 59 runs at the budget and the accent only on the one finish.

## Signs kept, with reason

- Weight 600 on h3 and run-in labels: Trebuchet MS has no 500 face on macOS, so 500 renders as 400 and the labels would lose their role.
- Two sheets side by side (the paper half and our half): kept because the brief asks for both halves at equal standing; their contents and lengths differ.

## Not checked

- No spoken screen-reader session and no usability session with people.
