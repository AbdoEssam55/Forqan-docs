# Stage 3: foundation teacher dashboard (EDU-006), verified locally 2026-12-12

Fake TEST accounts, local databases only.

## Decision recorded
The plan's "my students" needs a teacher-to-student link and none exists for the educational track. The link is a nullable `TeacherUserId` column on our own `EducationEnrollments` table (new migration `AddEducationEnrollmentTeacher`): no new table beyond the planned 11, nothing on any existing table changes. An admin sets it from the student's track card.

## API
| Case | Result |
|------|--------|
| Foundation teacher reads own dashboard | 200: only their active Foundation students, counters correct |
| Foundation teacher requests another teacher's dashboard / teacher list / assignment | 403 |
| Quran teacher, student | 403 |
| No token | 401 |
| Admin opens any teacher's dashboard, lists foundation teachers, assigns | 200 |
| Assign to a Quran-only student / to a user who is not a foundation teacher | 404 / 400 |
| Teacher list | only Teachers holding the access claim (the Quran teacher is excluded) |

## Browser
Teacher dashboard: three stat cards, status filters, search, table with "Open" button; admin: same plus a teacher switcher; student page: foundation-teacher selector. Levels and last activity are empty by design until Stage 4.

## "Needs follow-up" rule
No recorded activity for 7 days, counted from the last activity or, with none, from the track start date (unit-tested).
