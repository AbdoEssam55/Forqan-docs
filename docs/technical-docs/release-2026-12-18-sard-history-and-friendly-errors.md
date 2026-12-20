# Release 2026-12-18: sard follows its own history, free sard covers stops, friendly errors

Merged into `main` and deployed by the "Build & deploy" workflow (GitHub Actions to GHCR, then Coolify).

| Repository | Merge commit | Live check |
|---|---|---|
| `Alforqan-Backend` | `111c59c` | `GET /health` is Healthy. An invalid request answers with a plain Arabic sentence and a reference number (`ERR-...`), which only the new code does. |
| `Alforqan-Frontend` | `6c92220` | `GET /api/health` reports `6c9222002271cadf4701b513124da26a50f654bc`. The login page returns 200. |

The backend was pushed first and the frontend straight after. No database migration.

## What changed

**Sard (backend)**
- The next sard stop no longer follows how far the student has memorised. It is the stop after the furthest one passed in a real session. Before the first real session, the starting stop set on the profile applies. With no history, the first stop.
- The startup step that marked stops as passed up to the memorisation point now only seeds students with no sard history.
- A passed free sard (سرد حر) that recites a whole stop, from the end of the previous stop to its own boundary, counts as passing that stop. It need not start at the beginning of hifth and can cover several stops in a row. Covered stops are listed as passed on the student's sard status.
- New memorisation stays held at the next unpassed stop. A student whose hifth is already past such a stop gets a separate message (`SARD_GATE_STUDENT_PAST_STOP`).
- Changing a student's sard stop on the profile is for admins only (the user who manages sard). For anyone else the server leaves the stop and its passes alone, and the profile field is read-only with a short note.
- Opening a regular sard needs the manage-sard permission, so teachers cannot open one, including for a stop the student has not reached. This was already true.

**Revision (frontend)**
- A revision range is open to the whole mushaf on the evaluation screen, the revision homework step and the assignments page. One switch brings the old cap back: `REVISION_RANGE_LIMITED_TO_MEMORISED` in `revision-range-policy.ts`.

**Messages (both)**
- Friendly-error layer from `fix/user-friendly-errors`: teachers read a plain sentence plus a reference number, never codes or system text.
- One word for the stop everywhere: «وقفة السرد». The revision-submission edit limit says twice in every message, as the code allows.

## Who is blocked from new memorisation

Checked read-only on production before the push: **one student**, who is past a stop he has never recited, regular or free. A second candidate is not blocked because a passed free sard covers all her remaining stops. Names stay out of this note; the query that finds them is `sard-blocked-students.sql` (kept with the working files).

## Checked

- Backend: 662 tests pass. (Afterwards, on 2026-12-20, one older test, `HifzProgressHelperTests.DefaultMemorizationRange_...`, was rewritten: it still described the rule before 2026-12-01 (open on the ayah already reached, span three) while the code follows the deliberate newer rule (open on the next ayah, span two). No production code changed.)
- Frontend: 82 unit tests pass, typecheck is clean, `next build` succeeds.

## Not checked

- The screens in a browser (read-only profile field, the new dialog sentence, the open revision range).
- A non-admin editing a student's sard stop on the live site: covered by the design and a unit test of the request flag only.
- The backend version itself: the API does not report one, so it is confirmed only by the new error format.

## Known gaps

- A passed sard cannot be withdrawn once the student's hifth is past that stop. More students can now be in that position.
- Not built: a rule that stops a regular sard for a stop the student has not reached, since only admins can open one.
- Not wired: a message telling a non-admin that the stop change was ignored (the server ignores it silently), and a message for a free sard that covers only part of a stop.
