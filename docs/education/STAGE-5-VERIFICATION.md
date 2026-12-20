# Stage 5: content editor, assignment, report: verification notes

Fake TEST accounts only, local databases only (`Alf_Edu_Dev_App`).

## EDU-011: curriculum tree (2026-12-20)

### API, real tokens (21 checks, all passed)
| Case | Result |
|------|--------|
| Admin reads the tree | 200, drafts included (the seeded unpublished lesson shows) |
| Create level / lesson | new items start as drafts; titles trimmed; blank title 400; lesson in a missing level 404 |
| Reorder lessons / levels | persisted; a partial or foreign id list is rejected (400) |
| Rename level | saved |
| Delete an assigned or used level | 409, nothing removed |
| Delete an unused lesson / level | 200, its cards and exercises go with it |
| Foundation teacher (holds the access claim), Quran teacher, student, parent | 403 on tree, create, delete and reorder |
| No token | 401 |
| Student curriculum afterwards | still loads (no regression) |

### Browser (as the TEST admin)
- The Curricula page shows both levels, draft and published badges, card and exercise counts. Screenshot: `screenshots/edu-011-editor.png`.
- Arrow buttons move a lesson at once and show "order saved"; the order was restored afterwards.
- Add level through the form; delete an unused level (confirmation dialog first); delete of the assigned seeded level is refused with the Arabic "students already used this" message and the level stays.
- Drag and drop uses the browser's native events; it was not exercised by the automated browser, only the arrows were (see open item).

### Bug found by live testing, fixed on the spot
A foundation teacher who typed the Curricula address saw the editor's title and "add level" box above a load-failed message. The server had refused the data, but the controls should not show. The page now shows only "editing curricula is for the admin only" for non-admins.

### Tests
Backend: 680 pass. Frontend: 87 unit tests pass; type-check clean.

### Open item
Native drag and drop needs one manual try in a real browser by Abdo (the arrows cover the same function and are keyboard accessible).

## EDU-012: lesson editing, image and audio upload (2026-12-20)

### Storage (Q3, answered from code)
Files go to `wwwroot/education/images` and `wwwroot/education/audios` on the API server and are served by the existing static-file middleware. Production already mounts a persistent volume at `/app/wwwroot` (`docs/technical-docs/github-actions-deploy.md` in the backend repo), so uploads survive deploys. No schema change, no migration.

### Rules
- Images: decoded to prove they are pictures, shrunk to at most 1280 px on the long side, re-encoded (JPEG, or PNG when there is transparency). Limit 10 MB before compression.
- Audio: mp3, m4a, wav, ogg, checked by the file signature (a renamed text file is refused). Limit 15 MB.
- Stored under a random name; the client's file name is never used. A card can only point at our own media URLs (not an outside address).

### API, real tokens (23 checks, all passed)
Upload an image (a 6.4 MB test picture became 570 KB and is served back as a static file), upload audio, refuse a fake image, a fake audio file, a wrong extension, an unknown kind (404) and an image over 10 MB (413); add text, image and audio cards, refuse a card with an outside URL or empty text; reorder, edit and delete cards; edit lesson title, type and intro text; lesson detail returns cards in order. Foundation teacher, student and parent are refused (403) on detail, add card, upload and delete; no token is 401.

### Browser
As the TEST admin: open a lesson from the tree, upload an image through the real file input, add it with a caption, add a text card, move a card up, save the lesson title. The preview shows the lesson exactly as the student sees it (it uses the same card component as the student screen). As the TEST student: a published lesson with an image card shows the image.

### Bug found by live testing, fixed on the spot (Stage 4 code)
The student lesson screen used the stored media URL as it was (`/education/images/...`), which points at the API server, so any image or audio card would have been broken for students. Stage 4's seed had no media, so it never showed. Both screens now resolve media through the shared helper that profile pictures already use.

### Tests
Backend: 696 pass. Frontend: 87 unit tests pass; type-check clean.

### Not captured
A screenshot of the lesson editor with cards (the checks above were by automated browser; the page layout screenshot should be taken in the final Stage 5 pass).

## Drag and drop in the tree (EDU-011 open item, tested 2026-12-20 by automated browser)
Dragging a lesson onto another lesson of the same level reorders it ("order saved", still in that order after a reload); dropping a lesson onto a lesson of a different level is ignored; dragging a level's handle onto another level reorders the levels and survives a reload. Note: the "install the app" banner at the bottom of the screen can cover a drop target on small windows; it is part of the existing app, not of the editor.

## EDU-013: exercise editor and student-identical preview (2026-12-20)

### What it is
Multiple-choice exercises on a lesson (the plan names no other kind): a question, an optional picture, 2 to 6 different options, one correct answer. Add, edit, reorder (arrows) and delete. Preview: the editor renders the student's own lesson screen component, fed from the saved lesson; answers are marked on the page (the editor knows the correct answer) and never recorded, and the preview has a restart button and no links into the student area. No schema change.

### API, real tokens (20 checks, all passed)
Add; refuse blank question, one option, seven options, empty option, duplicate options, correct answer outside the list, negative index and an outside picture URL (all 400); missing lesson 404; reorder (a partial list is refused); edit; the lesson detail returns exercises in order with the correct answer; the tree counts them; an exercise a student answered cannot be deleted (409) while an unused one can; foundation teacher, student and parent are refused (403) on add, edit, delete and reorder.

### Browser (as the TEST admin)
Add an exercise with a picture upload and three options; a duplicate option is refused with a clear message; reorder with the arrows; edit and save. Preview: played the whole lesson: nothing is marked before answering, a wrong pick shows red and the right one green, a right pick shows the success sentence, and the score is correct (0 of 4 gives 0%, 2 of 4 gives 50%). Screenshot: `screenshots/edu-013-lesson-editor-with-exercises.png` (taken on the preview's result screen).

### Bug found by reading the code while building this (Stage 4 code), fixed
The student screen showed an exercise's picture from the raw stored address (the same problem EDU-012 fixed for cards), so exercise pictures would have been broken for students. It now uses the shared address helper.

### Tests
Backend: 701 pass. Frontend: 92 unit tests pass; type-check and lint clean (the two old unused-import warnings in the student player were removed).

### Kept test data
The test database now keeps the content built during these checks (levels "TEST ...", lessons with cards and exercises, one exercise with a recorded student answer) so Stage 5 can be tested by hand. A full seed script covering every part of the section is planned for the end of Stage 5.

## EDU-014: drafts, review, publish, unpublish, copy (2026-12-20)

### Migration (needs Abdo's approval before any shared or production database)
`AddEducationLessonReview`: three new columns on our own `EducationLessons` table and nothing else: `IsReviewed` (bit, default 0), `ReviewedAt` (datetime2, null), `ReviewedByUserId` (nvarchar(450), null). Existing rows get "not reviewed". The snapshot diff contains only those columns. Applied so far only to the local development database (`Alf_Edu_Dev_App`) by starting the API; **not applied to production**. Production has no Education content yet, so nothing there changes meaning.

### Rules (Q8 default: a review tick, no separate reviewer role)
- A lesson can be published only when it has at least one card or exercise AND the review tick is set.
- Any content edit (details, cards, exercises) clears the tick. A lesson that is already live stays live (students are not pulled out of a lesson) but shows "needs review" until it is ticked again. Un-ticking is not an edit.
- A level can be published only when one of its lessons is live. Students see a lesson only when the lesson AND its level are published and the level is assigned.
- Unpublish is always allowed; students keep their progress and history.
- Copy lesson / copy level: an unreviewed draft with its own cards and exercises (pictures and audio are shared files, not duplicated). A copy of a level copies all its lessons.

### API, real tokens (29 checks, all passed)
Publish before review refused (409); reviewed but empty lesson refused (400); a level with no live lesson refused (400); review tick; publish; level publish; edit after publishing keeps it live and clears the review; the real TEST student sees the published lesson (not the draft), the exercises carry no correct answer, the server marks the answer, and an unpublished lesson or level disappears for the student while the progress row stays; copies are drafts with the same content; unused copies can be deleted; foundation teacher, student and parent are refused (403) on review, publish, unpublish and copy.

### Browser (as the TEST admin)
In the lesson editor: the empty lesson shows what blocks publishing and the button is disabled; adding a card clears the tick; ticking it enables publish; publish and unpublish update the badges. In the tree: draft lessons show a disabled publish button with the reason as a tooltip; copy lesson and copy level work; unused copies were deleted through the delete dialog. Screenshot: `screenshots/edu-014-tree-publish-copy.png`.

### Mistake in my own test, worth knowing
My first cleanup tried to delete the real level 3 (not its copy) by mistake; the delete guard refused it twice (the level has students and an assignment), and nothing was lost. This is the guard working as designed.

### Tests
Backend: 710 pass. Frontend: 95 unit tests pass; type-check and lint clean.

## EDU-018: assignment screen (2026-12-20)

### What it is (screen 9)
"التكليفات" under the Education sidebar item, for admins and foundation teachers. Assign a whole level or a single lesson to one student or to a group (a chosen set of students), with an optional start date; edit the start date; cancel (the row stays as history). No schema change: it uses the Stage 4 `EducationAssignments` table, so the seeded rows now show in the same list.

### Rules
- An admin can assign to any student with an active Foundation enrollment; a foundation teacher only to her own students (the enrollment's teacher). If any chosen student is not allowed, nothing is created.
- Only published content a student could actually open: a published level, or a published lesson inside a published level. Drafts are refused (409).
- The same active assignment again is skipped, not duplicated. A cancelled one can be given again.
- Alerts (Q4, as agreed): the student and each linked parent get an in-platform alert (the existing bell, with the live push) when something is assigned and when it is cancelled; never on a date edit; never for a student without an active Foundation enrollment; a failing live push does not fail the request. Clicking the alert opens the learner's learning page. Wording (Arabic, no English terms inside): title "تكليف جديد" / "إلغاء تكليف"; student: "تم تكليفك بمستوى جديد: {العنوان}" (or "بدرس"), with "(يبدأ في {التاريخ})" when the start is later; parent: "تم تكليف الطالب {الاسم} بمستوى جديد: {العنوان}"; cancel: "تم إلغاء تكليف المستوى: {العنوان}" and for the parent "... للطالب {الاسم}: ...". **Abdo to review this wording.**
- Two new notification types (`EducationAssigned`, `EducationAssignmentCancelled`) are stored as a number in an existing column; no migration.

### API, real tokens (33 checks, all passed)
Admin options list only Foundation students and published levels (the draft level is hidden); a teacher's options list only her own student; a teacher assigns to her student; the student's and the parent's bells show the Arabic alert (the parent's names the child) and an unrelated Quran-only student gets nothing; a repeat is skipped with no second alert; a teacher naming another teacher's student is refused (403) and nothing is created; an admin assigns a lesson to a group with a start date; both targets, no students, unknown level and a draft level are refused (400, 400, 404, 409); a student with no Foundation track is refused (403); lists are scoped (teacher: hers; admin: all); date edit saves with no alert; a teacher cannot edit or cancel another teacher's student's assignment (404); cancel keeps the row and alerts the student and parent; cancelling twice gives 409; student, parent, Quran-only student and a Quran teacher (no access claim) get 403 on every call; no token 401.

### Browser
As admin: the sidebar item; an empty form is refused with a clear message; create a lesson assignment for both students with a start date (rows show "not started yet"); edit a date; cancel through the confirmation dialog; the cancelled tab keeps the history. As the foundation teacher: only her student in the list and in the dialog. As the student: the bell shows the alert and clicking it lands on the learning page. Screenshots: `screenshots/edu-018-assignment-dialog.png`, `screenshots/edu-018-assignments-list.png`.

### Bugs found while building, fixed
- **My Arabic wording:** a unit test caught "بـمستوى" (a stray tatweel); fixed to "بمستوى" / "بدرس".
- **Breadcrumb:** on the new page it read "الواجبات" (the Quran homework page), because breadcrumbs matched the URL word alone. Pages directly under `/education` now use the Education sub-item names, which also adds proper crumbs to Curricula and My students. The Quran homework page keeps its own label (checked).

### Tests
Backend: 722 pass. Frontend: 101 unit tests pass; type-check and lint clean.

## Test cleanup outside Education (2026-12-20)
The backend suite no longer has any failing or intermittently failing test (672 of 672 on `main` plus the fixes; repeated full runs).
- **Intermittent failure, fixed (a race in test code):** `ErrorHandlerMiddlewareTests` and `MistakeHistoryHomeworkScopeTests` both installed a stub into the process-wide `ServiceProviderHelper.Provider`, so one could replace the other's stub while it ran. They now share one xUnit collection and use a per-test scope that restores the previous provider (`Tests/.../Support/ServiceProviderScope.cs`). Branch `fix/test-service-provider-race` (from `main`).
- **Stale test, updated (code was right):** `HifzProgressHelperTests.DefaultMemorizationRange_from_end_starts_at_nas_not_fatiha` expected the behaviour from before commit `a7b3f0f` (2026-12-01, "Default new memorization starts at the ayah after the last memorized one"): open on the ayah already reached and span three. That commit deliberately changed it to open on the next ayah and span two, with a written reason, and the code follows it. The test is rewritten to the current rule and extended (no progress in both directions, start after the last memorized ayah, crossing a surah boundary such as Al-Ahqaf 46:35 to Al-Jathiya 45:1, and the explicit span). No production code changed. Branch `fix/hifz-default-range-test` (from `main`).
- **Old type-check "errors" in earlier notes:** the two missing packages (`pdfjs-dist`, `html-to-image`) are declared in `package.json`; they were simply not installed on that machine at the time. With dependencies installed the type-check is clean.

## EDU-020: progress report with PDF and image export (2026-12-20)

### What it is (screen 11)
- **Staff:** "التقارير التعليمية" under the Education sidebar item. Pick a student (an admin sees every foundation student; a foundation teacher only her own), see six summary cards and one row per lesson (level, lesson, status, score, date).
- **Parent:** a "تقرير التقدم" tab next to the lessons on the parent's page, for the selected child (own children only).
- **Export (the existing report tools, nothing new installed):** "طباعة / PDF" opens the shared branded report page (same logo, header rule, stat boxes and footer as the fee and attendance reports) whose print dialog saves a PDF; "تصدير صورة (JPG)" uses the existing exporter and downloads one JPG per A4 page.
- No schema change.

### What counts
- The lessons the student was given by an active assignment (whole level or single lesson) that a student could open today (published lesson, published level), plus anything the student already worked on, even if it was unpublished or the assignment was cancelled afterwards, so history never disappears.
- Status: completed (with score and completion date), in progress (start date), not started. Summary: assigned, completed, average score of completed lessons, correct answers (all recorded attempts), time from first open to completion, last activity.

### API, real tokens (23 checks, all passed)
The real TEST student completed a lesson through the API with 2 of 4 answers right (score 50). The teacher's report then showed it as completed with that score and date; the summary numbers (completed, attempts, correct answers) match the database exactly; counts add up; the average is the mean of completed scores; draft and unassigned lessons are absent; teacher name and track start are filled. Access: a teacher reading another teacher's student 403; admin reads any foundation student; a Quran-only student has no report (403); the teacher's list holds only her student; a parent reads her own child's report (200) but not another family's child (403); the other parent 403; a student on the parent route 403; student, parent, Quran-only student and a Quran teacher without the access claim all 403 on the staff routes; no token 401.

### Browser
As admin: picker, summary cards, lesson table; "طباعة / PDF" opens the branded page (logo, student name and code, track start, report date, six stat boxes, the lesson table, the Print/PDF and Export JPG buttons); "تصدير صورة" downloaded a real JPG (about 150 KB). As the parent: the report tab shows the child's report with both export buttons. As the foundation teacher: the picker holds only her own student. Screenshots: `screenshots/edu-020-report.png`, `edu-020-report-print-page.png`, `edu-020-parent-report.png`. Breadcrumb reads "القسم التعليمي > التقارير التعليمية".
The browser's own print dialog (which turns the branded page into a PDF file) was not driven by the automated browser; the page that goes into it is what was checked.

### Limitation found and logged (BUGS.md, EDU-B1)
"Time" is first-open to completion (elapsed), not active time: a lesson opened today and finished tomorrow reads about 24 hours. The report label now says "المدة من البدء حتى الإكمال" so it is not misleading.

### Tests
Backend: 736 pass. Frontend: 107 unit tests pass; type-check and lint clean.

## EDU-021: one real sample lesson built entirely through the editor (2026-12-20)

The acceptance run for screens 8, 9 and 11, done only through the real screens with the automated browser (no API shortcuts, no database edits):

1. **Admin, Curricula:** added the level "TEST المستوى النموذجي: القراءة الأولى" and a lesson of type letter, "TEST حرف الباء (الدرس النموذجي)".
2. **Admin, lesson editor:** saved the intro text; added three cards: a text card (بَ), an image card (a letter picture uploaded through the file input, with caption) and an audio card (a short test tone, clearly captioned as a test sound); added three exercises: "أي كلمة تبدأ بحرف الباء؟" (3 options), "ما هذا الحرف؟" (with a picture, 3 options) and "كم نقطة تحت حرف الباء؟" (4 options).
3. **Preview:** played the whole lesson in the editor's preview: 3 of 3 right = 100%.
4. **Review and publish:** publish was disabled until the review tick; ticked, published the lesson, then published the level.
5. **Foundation teacher, Assignments:** assigned that lesson to her student.
6. **Student:** the lesson appeared in the curriculum as the current lesson; the lesson screen showed the text, the picture (loaded) and the audio control; exercise 2 showed its picture; answered 2 of 3 right: result 67%.
7. **Teacher, Report:** the lesson shows as completed, 67%, with today's date; the summary moved to 2 of 6 completed, average 59%. The printable page lists the same rows.

Screenshots: `screenshots/edu-021-sample-lesson-editor.png`, `edu-021-student-lesson.png`, `edu-021-report.png`, `edu-021-report-print-page.png`. The picture and tone are stand-ins generated for testing (`seed/assets/`); Moataz's real content replaces them, as the plan says (content is not the agent's job).

### Findings from this run
- **Install banner (BUGS.md EDU-B2):** the app's floating "install the app" banner covers the student's main button. The lesson screen now leaves space below its buttons so they can scroll clear of it.
- **Test tooling, not a product bug:** the report's "Print / PDF" button opens the print dialog on its own, which freezes an automated browser; the print page was checked with that call switched off.

## Test data for hand testing (2026-12-20)
`seed/stage5-local-test-seed.py` (with `seed/README.md`) builds a rich fake data set through the real API: a varied curriculum (live, draft and empty levels; every lesson type; text, picture and audio cards; reviewed and unreviewed; with and without exercises), eight extra fake students with different progress (finished, partly finished, in progress, untouched, starting later, needing follow-up), and assignments in every state (whole level, single lesson, future start, cancelled, made by a teacher). It refuses to run on anything but a local server, takes passwords from environment variables, and is safe to repeat (a rerun adds nothing: checked).
Read back through the app's own API after seeding: the teacher dashboard shows 6 students and 2 needing follow-up; reports show completed lessons with scores of 100, 75, 25 and 0; the tree shows 5 live levels, 2 draft levels and one empty.
Two mistakes of mine in the script were found and fixed while building it: it treated the API's "201 Created" for a new student as a failure, and its accuracy setting made every answer right. Neither affects the app.
The local test database keeps all of this data.

## EDU-062: one-page Arabic guide for Moataz (2026-12-20)
`guide/guide-moataz-ar.pdf` (print-ready, one A4 page) and its source `guide/guide-moataz-ar.html` with the screenshots in `guide/img/` (taken from the real screens, using the sample lesson). Seven numbered steps, each with a picture: add a level, add a lesson, add cards (text, picture, audio and the file limits), add exercises (2 to 6 options, correct answer, optional picture), try it as the student sees it, review and publish, assign to students; plus a "remember" box (an edit removes the review tick, used content is unpublished and never deleted, copy, reordering, reports).
Checked: it renders on exactly one page (the PDF has one page) and every picture loads. Written for Moataz in plain Arabic with no technical terms; the closing line sends questions to Abdo. Worth a read-through by Abdo before it goes to Moataz.

## Correction: picture upload was only verified on Windows (2026-12-20)
The EDU-012 picture checks above ran against a local Windows server. On the live Linux server pictures were refused until the SkiaSharp Linux library was added (backend `e08baba`); see `STAGE-5-REPORT.md`, "Fix after going live". After the fix, picture upload on the live site answers 200 and the loaded test curriculum serves its pictures.
