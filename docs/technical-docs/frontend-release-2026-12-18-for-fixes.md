# Frontend release 2026-12-18: FOR fixes (PRs #13 to #27)

Repository: `Alforqan-Frontend`. Merged into `main` as commit `2189566` and deployed through the "Build & deploy" workflow (GitHub Actions to GHCR, then Coolify). Frontend only: no backend change.

Checked before the push: 70 unit tests pass, typecheck is clean, `npm run build` succeeds. After the deploy the live pages return HTTP 200.

| Issue | PR | Change |
|---|---|---|
| FOR-322 | #13 | Registration-method card: the amber "already recorded in this homework" line is now a small info icon with a tooltip. "Last 30 days" stays under it. |
| FOR-277 | #14 | Fee notice: inset, fully rounded `#C2410C` warning box with bold white text, icon and light shadow. Direction follows the locale. |
| FOR-127 | #15 | Mobile bottom nav for teachers and admins: Home first, three sidebar items, a More sheet for the rest, and a handle that shows or hides the bar. It starts hidden and the page spacer follows. |
| FOR-103 | #16 | Student home shows one "no open assignments" card instead of two. |
| FOR-88 | #17 | Complete-profile screen lists the missing required fields (name, nationality, phone). |
| FOR-79 | #18 | The seeded "Alforqan" tenant name and "General" stage name display as الفرقان and عام in Arabic. Display mapping only; stored data is unchanged. |
| FOR-78 | #19 | Breadcrumb shows the circle name and the session date instead of IDs. |
| FOR-72 | #20 | A note explains the limited surah list and marks the surah that holds the pending narration point. There is no "show all surahs" toggle, because range validation clamps to the allowed window. |
| FOR-70 | #21 | Shared `formatDueDate`: localized date, Cairo time, one line. Used in the list, reports, detail and student home. |
| FOR-63 | #22 | Circle-result dialog split into result, progress (with a clear warning) and homework steps. |
| FOR-61 | #23 | Confirm dialog before submitting an evaluation (memorization and revision). Save draft now reports success. |
| FOR-58 | #24 | Floating helper buttons collapse to edge tabs below the `lg` breakpoint. The "was it easy?" toast is small and at the top. |
| FOR-56 | #25 | The page indicator no longer floats over the Mushaf text on phones. |
| FOR-55 | #26 | Mushaf view and mark-tool buttons wrap instead of clipping on phones. |
| FOR-48 | #27 | Daily-submissions PDF export follows the status filter. It printed every row before. |

## Already on main, no PR

- FOR-57: the "tolerance override locked" line shows on two lines on mobile (commit `93e3adc`).

## Not included

- `fix/sard-continue-from-last-stop` (both repos) was held back at the time and released later the same day: see [release-2026-12-18-sard-history-and-friendly-errors.md](release-2026-12-18-sard-history-and-friendly-errors.md).
- FOR-53, FOR-43, FOR-183 and FOR-230 are waiting on checks.
