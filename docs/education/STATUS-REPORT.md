# Education section: status report (2026-12-12)

Plan: `Al-Furqan Education Section: Staged Execution Plan` (Stages 0 to 8, EDU-001 to EDU-063, 11 screens, 11 tables, 10 open questions).
Owners: Abdo (UI and review), Omar (final approval on open questions), Moataz (curriculum content).

## 1. Where we stand

| Stage | Scope | Status |
|---|---|---|
| 0 | Open questions, TEST accounts, feature flag, prototype | Done. Prototype approved 2026-12-11. Some open questions still open (see section 5). |
| 1 | Foundation: enrollments table, access claim, route group, sidebar item, permission matrix | Done, live in production. |
| 2 | Tracks: choice at registration, track card, add the other track | Done. |
| 3 | Foundation teacher dashboard | Done. |
| 4 | Student learning: content tables, curriculum, lesson, exercises, progress, parent read-only | Done. |
| 5 | Content editor, assignment screen, progress report, guide | Done and live in production since 2026-12-20 (still admin-only behind the flag). See `STAGE-5-REPORT.md`. |
| 5b | Course layer and live class (EDU-067 to 072), live sessions only | EDU-067 (course layer) and EDU-069 (presentation mode) live. EDU-068, 070, 071, 072 not started. See `PLAN-ADDENDUM-2026-12-20.md` and `STAGE-5-REPORT.md`. |
| 6 | Games on a content-agnostic engine, plus three foundation games (EDU-064 to 066) | **Not started.** |
| 7 | Live room, contests (EDU-047, 048) before the collaborative whiteboard (EDU-044) | **Not started.** |
| 8 | Stabilization, load tests, bug list, rollout plan | **Not started.** |

Plan size: about 100 working days in total. Stages 1 to 4 are about 24 of those days in the plan's estimate. Stage 5 (about 21 days) is the largest piece left, then 6 (17), 7 (34) and 8 (5 plus fixes).

## 2. What exists now

### Stage 1: foundation (live in production)
- Feature flag `Education` (per tenant, host-managed). Missing or off means the whole section answers 404 and the sidebar item is hidden.
- `AccessEducationClaim`: admins only by default. A foundation teacher is an existing Teacher account given this claim.
- `EducationEnrollments` table (one row per student and track).
- Sidebar item "القسم التعليمي" with a "جديد" badge, route group, server-checked guards, permission-matrix tests.

### Stage 2: tracks (EDU-004, EDU-005)
- Registration form: two track cards (Quran, Foundation), a choice is required before saving.
- Student page: track card for admins and "Add the other track" with a confirmation modal.
- Students see one tab per track they are enrolled in.
- Admin-only API to read and change enrollments; a student reads only their own.

### Stage 3: teacher dashboard (EDU-006)
- Three stat cards (students, active levels, needs follow-up), status filters, search, student table with "Open".
- A teacher sees only their own students. An admin can switch between teachers and sets each student's foundation teacher from the student's track card.
- "Needs follow-up" means no activity for 7 days (counted from the last activity, or the track start date when there is none).

### Stage 4: student learning (EDU-010, 015, 016, 017, 019)
- Seven new tables: levels, lessons, cards, exercises, attempts, progress, assignments.
- Student curriculum: locked, current and done lessons, one lesson unlocks at a time.
- Lesson screen: single centred column (max 720px), large type, cards, exercises with instant feedback, result screen with the next lesson.
- Exercises are marked on the server and the correct answer is never sent in advance. Every attempt and the progress are recorded.
- Parents get a read-only curriculum for their own foundation children only.
- The teacher dashboard now shows level, last activity and active levels from real attempts.

## 3. Safety rules (how the hidden rollout is enforced)
- The section is invisible to everyone unless the `Education` flag is on for the tenant AND the user holds the right claim.
- In production the flag is on for the `alforqan` tenant and only 3 Admin accounts hold the staff claim. Students and parents hold the learner claim but see nothing until an admin enrolls a student in the Foundation track.
- No existing table, column or row was changed. New tables only. The only existing-data effect is one new permission row per student and parent (see section 6).

## 4. Tests and verification
- Backend: 626 pass. (Status as of 2026-12-12; it has grown since and the suite has no failing tests.)
- Frontend: 56 unit tests pass. Type-check is clean.
- Each stage was also checked live against a local API and database with real tokens and in a browser, as every role. Notes: `STAGE-1-VERIFICATION.md` to `STAGE-4-VERIFICATION.md`.
- Bugs found by live testing were fixed on the spot (listed in the stage notes). `BUGS.md` is empty of open items.

## 5. Still to do

### Stage 5 (about 21 days): content editor, assignment, report (built, see `STAGE-5-REPORT.md`)
EDU-011 curriculum tree with drag to reorder; EDU-012 lesson editing with image and audio upload and compression; EDU-013 exercise editor and student-identical preview; EDU-014 drafts, publish, unpublish, copy lesson or level, review step; EDU-018 assignment screen (level or lesson to a student or group, start date, edit, cancel; replaces the seeded assignments); EDU-020 progress report with PDF and image export, parents see their own children only; EDU-021 one real sample lesson built through the editor; EDU-062 one-page guide for Moataz.

### Stage 6 (about 17 days): games
Game screen component with zero server requests during play; Gradual Erasure, Memorization Ladder, First Words, Order the Ayat; `game_results` and points; game homework; "Play" button on the assessment page.

### Stage 7 (about 34 days): live whiteboard
Live session tables, teacher room, student join by link without an account, polling sync every 2 seconds, collaborative whiteboard, give and take the pen, reconnect, live play, two-student contest, measurement counters and cleanup job. Polling only; any WebSocket needs your approval after the measurements.

### Stage 8 (about 5 days plus fixes): stabilization
End-to-end automated test, load tests on the real server, bug list cleared, permission sweep across all 11 screens, rollout plan for the flag.

### Open questions (from the plan)
Answered or defaulted: Q1 (a foundation teacher is a Teacher plus the claim), Q9 (hidden until everything is done), Q3, Q7, Q8 (defaults recorded in `DECISIONS.md`). Still need an answer from you or Omar: Q2 fees (not built), Q4 notification detail, Q5 hosting capacity, Q6 expected foundation student numbers. Q3 and Q8 matter before Stage 5, Q7 before Stage 6.

## 6. Production deployment notes (this merge)
- Two migrations run at startup: `AddEducationEnrollmentTeacher` (one nullable column and an index on our own `EducationEnrollments` table) and `AddEducationContentTables` (7 new tables).
- First startup adds one `LearnEducationClaim` row per student and parent (about 286). Nothing existing is edited or deleted.
- Backups taken before the deploy: both production databases (kept locally under `_backups`).
- To switch the section off at any time: set `IsEnabled = 0` for the `Education` row in `TenantFeatureFlags`, or use the host feature-flags page.

## 7. Time spent against the estimate
Stages 0 to 4 (prototype, setup, four stages with live checks) were done in this working session. The plan estimates about 24 working days for Stages 1 to 4 alone, so this is not comparable to a human schedule; the remaining stages are mostly UI and file handling and should be sized from this pace only with caution.

## 8. Credentials
Kept out of the repository on purpose. See the private file on Abdo's machine (not committed).
