# UI review

**Audited:** 2026-12-30
**Baseline:** `UI-SPEC.md`
**Screenshots:** Captured at 1440px, 768px and 390px. A 320px pass and 200%/250% text checks also ran.

## Pillar scores

| Pillar | Score | Finding |
|---|---:|---|
| Copywriting | 3/4 | The opening result is direct and preserves the inconclusive outcome. The paper and reproduction sections still need careful reading. |
| Visuals | 4/4 | The budget-wall figure identifies the only completed run, and the 60-run bench remains the main interactive exhibit. |
| Color | 4/4 | The accent marks the one completed run and selected states. Automated WCAG A/AA scans found no violations in light or dark mode. |
| Typography | 3/4 | The serif reading text and sans headings match the contract. Long research passages make the phone page lengthy. |
| Spacing | 4/4 | Cards, controls and the run list remain readable from 320px through desktop and at 250% text. |
| Experience design | 3/4 | Formula selection, run evidence, comparison, export, retry, skip-link focus and reduced-motion behavior were tested. No spoken screen-reader session was run. |

**Overall: 21/24**

## Priority fixes

1. The public build expected private run files that are absent from this package. It now checks the included row and analysis hashes, verifies the 60-row outcome split, and names the withheld files. Receipt-level validation remains out of scope for this public build.
2. The mobile shortcut duplicated the original formula-bench link and inherited an unreadable text color. The original action is hidden at phone widths, and the shortcut now uses the site's button colors.
3. The keyboard skip link did not move focus to the main content. `main` now has `tabindex="-1"`.

## Detailed findings

### Copywriting (3/4)

`src/main.ts:72-78` states the paper's result in shorter sentences and avoids repeating the primary result in the extension section. The only run that finished and the 59 capped runs remain explicit. The phone page is still long because it presents the paper, reproduction, limitations and the full bench on one route. This is useful detail for a research reader, though the opening could be shorter in a later pass.

### Visuals (4/4)

The custom budget wall at `src/main.ts:80-85` gives the one completed run a clear visual mark. The selected run at `src/site.css` uses both a left border and a text marker, so selection is not communicated by color alone. The paper and study remain side-by-side on desktop and stack into one column on narrow screens. The mobile case shortcut at `public/mobile-case-access.js:7-23` appears once and has the same button treatment as the desktop action.

### Color (4/4)

Colors come from the declared tokens in `src/site.css:1-9`. The teal accent is used for the completed run, selection and link underlines. Axe found zero WCAG 2.1 A/AA violations in light and dark color schemes.

### Typography (3/4)

The design uses the declared system sans, Georgia and monospace faces in `src/site.css:2,12-18`. At phone width, long identifiers and the comparison table wrap without widening the page. The full mobile page remains lengthy due to the amount of research detail.

### Spacing (4/4)

Card padding and text sizes adapt to narrow widths in `src/site.css:20,46-52`. Browser checks found no horizontal overflow at 320px, 390px, 768px or 1440px. At 390px, text scaling to 200% and 250% also stayed within the viewport.

### Experience design (3/4)

The browser check covered all four formula choices and all 15 runs for each formula, run selection, comparison, the five-step walk-through, pause, export and export validation, retry after a blocked data request, keyboard navigation, and reduced-motion mode. The loading and error states are in `index.html:15-21`, with the error exposed as an alert. No VoiceOver or other spoken-reader session was run.

## Performance

Lighthouse 13.9.1 on the local production build scored 100 for performance, accessibility and best practices in both profiles. SEO scored 60 because the page retains its `noindex` directive. Mobile LCP was 1.5s, TBT 0ms and CLS 0. Desktop LCP was 0.4s, TBT 0ms and CLS 0. No field data is available from a local run.

## Files audited

- `index.html`
- `src/main.ts`
- `src/site.css`
- `src/base.css`
- `public/mobile-case-access.js`
- `public/mobile-case-access.css`
- `build/project_data.py`
- `UI-SPEC.md`
- `UNSLOP_REVIEW.md`
- `README.md`
- `PUBLICATION_SCOPE.md`
