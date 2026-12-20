# Stage 5 report: content editor, assignments, progress report (2026-12-20)

## Done
| Task | What | Where |
|------|------|-------|
| EDU-011 | Curriculum tree: levels and lessons, drag or arrows to reorder, delete guard | Curricula page |
| EDU-012 | Lesson editor: details, text / picture / audio cards, upload with image compression | Lesson page |
| EDU-013 | Exercise editor (multiple choice, 2 to 6 options, optional picture) and a preview that is the student's own screen | Lesson page |
| EDU-014 | Drafts, review tick, publish, unpublish, copy lesson, copy level, safeguards | Tree and lesson page |
| EDU-018 | Assignments: a level or lesson to a student or a group, start date, edit, cancel, alerts to student and parent | Assignments page |
| EDU-020 | Progress report with PDF and image export; parents see their own children only | Education reports page, parent tab |
| EDU-021 | One sample lesson built entirely through the editor, assigned, finished by a student, read in the report | acceptance run |
| EDU-062 | One-page Arabic guide for Moataz | `guide/guide-moataz-ar.pdf` |
| EDU-060 | Permission matrix extended: every editor action refuses a teacher (found by reflection) | tests |

Branches (all local, not pushed): `edu/stage-5-content-editor` in the three repos is the integration branch; each feature also has its own `edu/EDU-0xx-...` branch, merged into it.

## Verified on TEST accounts
Every feature was checked live against a local API and database with real logins, as admin, foundation teacher, student, parent, Quran-only student and a Quran teacher, and in the browser. Details, numbers and screenshots per feature: `STAGE-5-VERIFICATION.md` (about 190 live API checks in total). Highlights: the sample lesson goes from empty editor to a student's 67% and the teacher's report with no API shortcut; alerts reach the student's and the parent's bell and open the learning page; a teacher can never edit content, reach another teacher's students, or read their reports; a parent reads only their own child.

## Matches prototype
Yes for screens 8 (editor), 9 (assignments) and 11 (report): tree, editor with live student preview, drag to reorder, upload, draft / publish / unpublish / copy, assignment dialog with edit and cancel, summary plus table with PDF and image export, parent view. Differences: exercises are multiple choice only (the plan names no other kind); a "group" is a chosen set of the teacher's own students (the section may not read halaqat); the teacher cannot edit content (only admins, as the plan says for Moataz).

## Tests
- Backend: 738 pass, 0 fail (three runs in a row).
- Frontend: 107 unit tests pass; type-check clean; production build succeeds with all 10 Education routes.
- New tests this stage: roughly 110 backend and 52 frontend.

## Bugs
- **Fixed now:** media addresses on the student screen (pictures, audio and exercise pictures would have been broken: Stage 4 code); a breadcrumb that read "الواجبات" on the new page; the editor's controls showing to a teacher who typed the address; an Arabic wording typo caught by a test; the install banner covering the lesson screen's buttons (mitigated).
- **Outside Education, fixed on request:** a race between two test classes and a stale Hifz test (see `STAGE-5-VERIFICATION.md`, "Test cleanup").
- **Open, in `BUGS.md`:** EDU-B1 (the report's time is elapsed, not active, time) and EDU-B2 (the global install banner; mitigated on the lesson screen).

## Assumptions that turned out different
- Q3 (files): local server storage, and production already keeps `/app/wwwroot` on a persistent volume, so lesson pictures and audio survive deploys.
- Q4 (alerts): the existing in-platform notifications were enough; no external service.
- Q8 (review): a review tick on the lesson, no separate reviewer role.

## Needs Abdo before going live
1. **Approve the migration** `AddEducationLessonReview` (three new columns on our own `EducationLessons` table; existing rows default to "not reviewed"; nothing else changes).
2. **Review the Arabic wording** of the assignment alerts (in `STAGE-5-VERIFICATION.md`, EDU-018) and the guide for Moataz.
3. Q2 (fees), Q5 (hosting capacity) and Q6 (expected number of foundation students) are still open; none is needed for Stage 5; Q7 (games from the start) is needed before Stage 6.

## Time
Stage 5 was done in this working session (about 21 working days in the plan's estimate, so not comparable to a human schedule).
