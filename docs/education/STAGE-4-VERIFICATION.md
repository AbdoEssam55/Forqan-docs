# Stage 4: student learning (EDU-010, 015, 016, 017, 019), verified locally 2026-12-12

Fake TEST accounts and a fake curriculum (`seed/stage4-local-test-seed.sql`, local databases only).

## New tables (migration `AddEducationContentTables`, 7 tables, nothing else)
EducationLevels, EducationLessons, EducationCards, EducationExercises, EducationAttempts, EducationProgress, EducationAssignments.
No existing table, column or row changes; no foreign key cascades into Students.

## API (real tokens)
| Case | Result |
|------|--------|
| Foundation student: curriculum | only published, assigned lessons; first is Current, the rest Locked |
| Open a locked lesson | 403 |
| Lesson payload | cards + exercises; exercises contain no correct answer |
| Answer (right / wrong / bad index) | marked on the server, attempt stored; bad index 400 |
| Complete before answering everything | 400 |
| Complete | score from the latest attempt per exercise; next lesson unlocks |
| Quran-only student, Quran teacher, staff teacher | 403 on every learner action |
| Parent: own foundation child | 200 read-only; another family's child 403; Quran-only child not listed |
| Teacher dashboard | now shows level name, last activity and active levels from real attempts |

## Browser
Student home with one tab per track and the curriculum (current highlighted, locked greyed, done ticked); lesson screen (one centred column, max 720px) with cards, instant feedback and result screen; parent view with no lesson links and a "view only" badge.

## Notes
- Seed text must be run with `sqlcmd -f 65001` (UTF-8), otherwise Arabic is stored garbled (test-data problem only).
- Assignments are seeded directly until the assignment screen is built in Stage 5 (as the plan says).
