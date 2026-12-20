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

Branches: `edu/stage-5-content-editor` in the three repos is the integration branch (pushed to GitHub); each feature also has its own local `edu/EDU-0xx-...` branch, merged into it.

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

## Published live (2026-12-20)
- **Backend** `40849df` (plus the fix `e08baba` below) and **frontend** `aa6f661` were merged into `main` of both repos and pushed, which runs the automatic build and the rolling deploy; the docs repo was merged too (`1175210`).
- **Checked from outside, without logging in:** before the deploy the new routes (`Education/Content/Tree`, `Assignments/Options`, `Reports/Students`) answered 404; after, they answer 401 (they exist and want a login). The new pages `education/assignments` and `education/reports` went from 404 to 200. Health checks answered 200 on both sites the whole time (no downtime). The backend deploy took about 3 minutes, the frontend about 3 minutes.
- **The migration** `AddEducationLessonReview` ran at the backend's start-up (the new version only answers after its migrations succeed). It adds three columns to our own `EducationLessons` table, which has no rows in production, so no existing data was touched. I took it that "publish it live after the Stage 5 tests" included approving this migration.
- **No production backup was taken this time** (the Stage 1 to 4 deploy had one). Not taken because the change is additive on an empty table and a rollback is a re-run of the older commit (Actions, Re-run jobs, or an older image tag in Coolify). The last backups are from 2026-12-12.
- **Who sees it:** unchanged. The section is still behind the `Education` flag and the admin-only claim, so only the three admin accounts that hold the Education claim see the new screens; students and parents see nothing until a student is enrolled on the Foundation track.
- **Not checked in production:** a logged-in look at the new screens, since that needs an account holding the Education claim (the TEST accounts exist only on the local database; no test data was added to production). Please open Curricula, Assignments and Education reports once as an admin.

## Fix after going live: picture upload on the Linux server (2026-12-20)
- **What was wrong:** the first attempt to load test content onto the live site found that **every picture upload was refused** ("unsupported or damaged file"), while audio worked. SkiaSharp (the library that checks and shrinks pictures) only brings its native part for Windows and macOS; the deployed server is Linux, so decoding failed. All my earlier checks ran on Windows, so they could not show it.
- **Reproduced on real Linux** (the official .NET 8 SDK image, run from Docker Desktop): before the fix 2 of 16 picture tests failed with `Unable to load shared library 'libSkiaSharp'`; with the fix 17 of 17 pass.
- **Fix** (backend `e08baba`, deployed): the package `SkiaSharp.NativeAssets.Linux.NoDependencies` (same version); a missing native library is now a clear, logged server error instead of "damaged file"; a test fails if the Linux package is ever removed. Live check after the deploy: picture upload answers 200.
- **Effect while it was broken:** from the Stage 5 deploy until this fix, adding a picture card or exercise picture in the live editor failed. Nobody had content there yet, so no data was lost.
- **Likely wider effect (not checked):** the app's older picture uploads (profile photos, logos) use the same decoding check and probably failed on the live server too. This fix should cover them; worth a quick try of a profile photo upload.
- **Lesson:** anything that uses native libraries needs one run on Linux before release.

## Change requested after going live: a student can follow one track or both (2026-12-20)
- **Problem (reported by Abdo, from the live site):** the track step of "إضافة طالب" was a single choice, so a student could not be registered on both the Quran and the Foundation track at once (the "add the other track" button on the student page was the only way).
- **Change:** the two cards are now switches. A student can follow the Quran track, the Foundation track, or both, and at least one is required before saving. Saving enrols every chosen track (one call per track; if one fails it is named and the other still saves). No backend change: a student could already hold both tracks on one account.
- **Checked locally:** the toggle in all four states (none, either, both); a student registered through the real wizard with both tracks has two active enrolments (confirmed in the database) and the student page says "enrolled in both tracks"; 8 new unit tests; type-check, 115 unit tests and the production build pass.
- **Status: live.** Frontend `365d41b`, merged into `main` as `b921fd9` (2026-12-20) and deployed. Checked from outside: the live site's scripts contain the new "one track or both" wording and no longer contain the old single-choice message; the site answered healthy throughout the deploy. Not yet tried by a logged-in user on the live site.
- **Test account:** asked for by Abdo (an admin with Education access to try this on the live site). Checked locally: an Admin created through the normal staff-user endpoint reaches the editor, assignments, reports and the students area. **Not created on the live site yet.**

## Test content loaded on the live site (2026-12-20, curriculum only)
Loaded with the seed script's guarded live mode as `emergency@alforqan.com` (password to be changed, it was shared in chat): 4 levels and 14 lessons titled "TEST بيانات: ..." (2 live levels, 1 draft, 1 empty; lessons of every type with text, picture and audio cards and exercises of 2 to 6 options). Read back from the live site: all pictures and the audio are served, there are no assignments and no foundation students, and a repeat run adds nothing. No students, logins or assignments were created, so nothing shows outside the Education screens. To remove it, delete the four levels on the Curricula page. Stray files from diagnosis: one test tone and one test picture (each about 10 KB) sit unused on the server's media disk.

## Still open
1. Review the Arabic wording of the assignment alerts (`STAGE-5-VERIFICATION.md`, EDU-018) and the guide for Moataz (`guide/guide-moataz-ar.pdf`).
2. Q2 (fees), Q5 (hosting capacity) and Q6 (expected number of foundation students) are still open; none is needed for Stage 5. Q7 (games for foundation students from the start) is needed before Stage 6.
3. Stage 6 has not been started, as requested.

## Time
Stage 5 was done in this working session (about 21 working days in the plan's estimate, so not comparable to a human schedule).

## Course layer live, test content replaced (2026-12-20, EDU-067)
- **Deployed:** backend `7380e5b` (migration `AddEducationCourses`, approved by Abdo: a new table plus one nullable column, index and foreign key on `EducationLevels`) and frontend `3d5de70`. Checked from outside: the new course route answers 401 and a made-up route answers 404; health 200 throughout. Still behind the `Education` flag and the admin-only claim.
- **Removed:** the six levels titled "TEST بيانات: ..." (the four loaded earlier plus two copies made since) with their lessons. Nothing else was touched.
- **Added:** one draft course "منهج نور البيان" with six empty draft levels (الحروف وأشكالها، الحركات، المدود، السكون، التنوين، الشدّة), taken from the progression the Aya Kids page lists. They are placeholders to be renamed or reordered once Moataz confirms level one. No lessons, text, pictures or audio. Nothing is visible to students (drafts).
- **Not checked:** a logged-in look at the new screens in the browser, and a browser run against a local database. Unit tests, type-check and the production build passed.

## Nour Al-Bayan structure loaded and presentation mode live (2026-12-20)
- **Sources for the level order** (public pages, not the book): the app store listing of Nour Al-Bayan (7 levels: letters, vowel marks, elongation, sukun, tanween, emphasis, recitation rules) and the stage list on a public learning site (letters, fatha, kasra, damma, madd, sukun, tanween, shaddah, connected reading). They do not fully agree, so the order below is a merge, **to be confirmed against Moataz's level one**.
- **Loaded on the live site** (course "منهج نور البيان", all drafts, unreviewed, not visible to students): 11 levels and 125 lessons.
  - الحروف الهجائية (28), الفتحة (28), الكسرة (28), الضمة (28), المدود (3), السكون (2), التنوين (3), الشدة (5).
  - Empty for Moataz: التفخيم, أحكام التلاوة, القراءة المتصلة.
  - Each lesson has plain text cards (the letter or mark itself and its name). **No book text, pictures or audio**: those come with level one. Lesson types use the existing ones (Letter, VowelMark) until EDU-010b.
  - The loader is `docs/education/seed/nour-al-bayan-structure.py` (no password in it, repeat-safe: a second run added nothing).
- **EDU-069 presentation mode, live** (backend `7739904`, frontend `466ae7e`, no migration): a full-screen, large-type view of a lesson for the teacher to share on Meet or Zoom. Keys: left arrow or space for next (the screen is right to left), right arrow for previous, F for full screen. The feed is cards only (no exercises or answers); teachers reach published lessons only, admins also reach drafts; students, parents and everyone else are refused. Entry point today: the "عرض في الحصة" button on the lesson editor (admins).
- **Tests:** backend 757 pass, frontend 126 pass, type-check and build clean. **Not checked in a browser** (no logged-in look at the new screens).
- **Not done yet in Stage 5b:** a way for a teacher (who cannot open the editor) to browse lessons and start presenting; EDU-068 class schedule, EDU-070 attendance, EDU-071 mastery, EDU-072 certificates. EDU-068 and EDU-070 each need a new table, so each needs a migration approved first.
