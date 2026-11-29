# New التسليمات (revision submissions) and تقارير الحلقة

## Context

The daily revision system (audio, listener, review, correction, "required daily" policy, deadlines, late flags) is causing chaos and is to be removed entirely. It is replaced by a plain submission: the student says which surah/ayah range they revised, and the teacher sees who sent what, and when, as the session starts. No grading, no correction.

Repos: `Alforqan-Backend`, `Alforqan-Frontend`, `Forqan-docs` (all under `c:\Users\Abdelrahman\resources\`).

## Behaviour

### Student / parent: التسليمات
- Sidebar button التسليمات (replaces the old staff list at `/submissions`), shown with `SubmitRevisionClaim`. Students and parents already have it by default.
- Halaqa picker only when there is more than one open revision homework (parents also see the child's name).
- Shows the assigned homework ranges, from/to surah and ayah, an optional note, إرسال, and what has been sent so far (date, time, range).
- Allowed as often as wanted while that homework is **Open**. No day windows, no deadline, no late mark. The whole homework may be sent at once or in parts.
- The range must run forward and sit inside one homework range. Repeats are allowed; only an identical range on the same day is refused.
- Each submission is dated when sent (halaqa-local date). No picking a past day.
- Closed only when the status becomes منجز (today: the teacher records the revision result in a session; unchanged) or the homework is cancelled/replaced. New homework is assigned from a session, as today.
- No open homework: empty state saying so.

### Teacher: تقارير الحلقة
- Card at the top of the session page, visible once the session has started. "Start session now" already lands on this page.
- One row per live-enrolled student: assigned homework range, then columns for the three days before the session date plus the session day.
- Each cell lists the ranges (surah and ayah) and send time, or ✗. Students who sent nothing in the window come first. "No homework" is shown separately from ✗.
- Dates are anchored on the session's date (`StartedAt`, else `ScheduledAt`), so reopening later shows the same days.
- Homework shown is the one that was due at this session, not one newly assigned from it (`AssignedFromSessionId != session`), including after it turns منجز.
- Access: same rule as managing/evaluating that halaqa's session (own halaqa for teachers, all for admin), policy `ViewSubmissionsClaim`.

### My calls (change any)
Optional note kept; session-day column added; parents keep submitting; no edit or delete of a sent submission.

## Approaches

| | Trade-off |
|---|---|
| **A. Slim the existing `StudentRevisionDailyLog` table (chosen)** | Keeps past ranges and dates; dropped columns and audio are unrecoverable. |
| B. New table, drop old | Cleanest, history erased. |

## Remove

- Backend: `Features/DailyRevision`, `DailyRevisionPolicy`, `RevisionReports`, `StudentAssignmentSubmissions`, `StudentRevisionSettings`, `StudentDailyRevisionLimits` with their controllers, services, repos, mappings, entities, enums and DI lines (`ModuleCoreDependencies.cs`, `ModuleServiceDependencies.cs`, `ModuleInfrastructureDependencies.cs`); `DailyRevisionAudioCleanupBackgroundService` (`Program.cs`); audio deletion block in `RecordSessionEvaluationOutcomeCommand.cs`; daily revision section of the PDF (`SessionEvaluationReportPdfDataBuilder.cs`, `EvaluationReportPdfGenerator.cs`, `SessionEvaluationReportPdfLabels.cs`); unused localization keys; tracked `wwwroot/revision-daily-audio/` files; old tests.
- Claims: delete `ManageSubmissionsClaim`, `CorrectDailyRevisionClaim`, `ReviewDailyRevisionClaim`, `ManageDailyRevisionPolicyClaim` (`TenantPoliciesHelper.cs`, `AuthorizationRoleService.cs`, `AuthorizationUserService.cs`, frontend `tenant-claims.ts`); migration removes stored claim rows. Keep enum value `DailyRevisionReviewed = 10` for old notifications.
- Frontend: `features/alforqan/daily-revision/`, `features/alforqan/reports/revision/`, routes `reports/revision` and `settings/daily-revision` (+ hub card, `settings-shell.tsx` link, `routes.ts`), old `submissions` list, related types, `tenant-client.ts` methods and messages; `DailyRevisionPanel` usages in `assignment-detail-content.tsx` (replace with a link to التسليمات), `session-student-report-content.tsx`, `halaqa-revision-evaluation-panel.tsx`.
- **Keep:** revision homework, in-session grading, student time zones, halaqa schedule, on-demand session start.

## Build

### Backend
- New `Features/RevisionSubmissions`, controller `API/V01/RevisionSubmissions`:
  - `GET mine`: caller's (or linked children's) open revision homeworks with halaqa, ranges and submissions.
  - `POST {assignmentId}`: from/to surah and ayah, optional note; returns the refreshed item.
  - `GET session/{sessionId}`: the teacher report.
- Reuse (move out before deleting old folders): `DailyRevisionCoverageHelper.TryValidateOrder` / `TryResolveRangeId`, `DailyRevisionAccessHelper.CanSubmit` / `ResolveSubmittedByRole`, note rules, `IsUniqueViolation`; also `HomeworkAccessHelper`, `HalaqaSessionAccessHelper`, `HalaqaLiveEnrollmentQueryHelper`.
- Table keeps: ids, `RevisionDate`, `PartNumber` (sequence within the day, guards double taps), range, `StudentNote`, submitted by/role/on. Drops: listener, audio, correction, review, accepted-range, `IsLate`, `UpdatedOn` columns.
- One migration: drop those columns, `Students.DailyRevisionRequired`, `Halaqat.DailyRevisionRequired`, the three unused tables. Update `AlforqanDbContext` and the model snapshot (it has lagged behind hand-written migrations; check the generated diff). Old refused or late rows will then look like ordinary submissions.

### Frontend
- `features/alforqan/revision-submissions/`: submit screen and session report card (added to `halaqa-session-detail-content.tsx`).
- Range picking per `.cursor/rules/quran-range-ux.mdc`: `SearchableSelect`, `useSurahs`, `SurahAyahNumberInput`, and `clampSliceToHomeworkRange` (move from `daily-revision-utils.ts`).
- `tenant-nav.ts` claim change; Arabic and English messages; mobile-friendly.

### Docs
- Save this design to `Alforqan-Backend/docs/superpowers/specs/2026-11-27-revision-submissions-design.md`, then write the implementation plan (writing-plans skill).
- Replace `daily-revision-log.md` and `revision-reports.md` with one `revision-submissions.md`; fix references in `session-start-window.md`, `halaqa-schedule.md`, `halaqat.md`, `student-settings-and-grades.md`, `student-assignments.md`, `docs/README.md`, frontend `daily-revision.md`.
- Sync `Alforqan-Backend/docs` into `Forqan-docs/docs` (currently missing 8 files, 2 outdated). Remove obsolete `test-cases/revision-daily` cases that cover removed behaviour and add new ones; the source `TestCases` repo is not on this workspace, so a later mirror sync from it could restore them.

## Order
Tests for the new rules first, then new backend, new frontend, removal, migration, docs. No commit or push without being asked.

## Verification
- `dotnet test` and `dotnet build`: submit allowed only on Open revision homework, range validation, same-day duplicate, report day columns across time zones, teacher access.
- Apply the migration to a local database copy and check old rows survive.
- Frontend `npm run lint` and `npm run build`.
- Browser run: student with two halaqat sends parts on different days; teacher starts a session and sees them; recording the revision result makes it منجز and blocks sending; new homework reopens it.
- Search all repos for `DailyRevision` leftovers.

## Deploy
Deploy backend and frontend together. Back up the database first (dropped data is unrecoverable) and delete `revision-daily-audio` on the server.
