# Revision Submissions Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the whole daily revision system with a plain range submission (التسليمات) and a teacher session report (تقارير الحلقة).

**Architecture:** A new `RevisionSubmissions` feature reads and writes the slimmed `StudentRevisionDailyLog` table. Rules and report assembly are pure static classes (unit tested without a database); handlers only load data and call them. Old features are deleted afterwards, in the same change as the migration.

**Tech Stack:** .NET 8, EF Core (SQL Server), MediatR, xUnit; Next.js, TypeScript, TanStack Query, next-intl.

**Spec:** `docs/superpowers/specs/2026-11-27-revision-submissions-design.md`

Paths: `B/` = `Alforqan-Backend/Alforqan/`, `T/` = `Alforqan-Backend/Tests/Alforqan.Core.Tests/`, `F/` = `Alforqan-Frontend/src/`.

## Global Constraints

- No `git commit` or `git push` unless the user asks. Work on branch `feature/revision-submissions` in both app repos; end each task with `git status`.
- Submitting is open exactly while the revision homework is `Open`: no day window, deadline, late flag or backdating.
- A submission is dated with the halaqa-local date (halaqa zone, else student zone, else UTC).
- Repeats are allowed; only an identical range on the same day is refused.
- Report days: session date minus 3, minus 2, minus 1, and the session date. Session instant = `StartedAt ?? ScheduledAt`.
- Policies: submit and "mine" use `SubmitRevisionClaim`; report uses `ViewSubmissionsClaim`.
- Note is optional, max 500, rendered as plain text.
- All UI strings in `F/messages/ar.json` and `en.json`; Arabic title strings are exactly `التسليمات` and `تقارير الحلقة`.
- Range pickers follow `Alforqan-Frontend/.cursor/rules/quran-range-ux.mdc`.
- Keep: revision homework, in-session grading, student time zones, halaqa schedule, on-demand session start, enum value `DailyRevisionReviewed = 10`.

## Review Focus

1. Ayah number beyond the surah's last ayah (or 0): refused, even inside a multi-surah homework (Task 1).
2. Student removed from the halaqa while homework is still Open: not listed, cannot submit (Tasks 1, 2).
3. Send near midnight / UTC date differs from halaqa date: shown under the halaqa-local day (Task 1).
4. Reopening an old session: shows that session's homework, not one assigned later or at this session (Task 3).
5. Double tap on إرسال: one row, a friendly message, no 500 (Task 2).

---

### Task 1: Submission rules

**Files:**
- Create: `B/Alforqan.Core/Features/RevisionSubmissions/Helpers/RevisionSubmissionRules.cs`
- Modify: `B/Alforqan.Shared/Resources/SharedResourcesKeys.cs`, `B/Alforqan.Api/Localization/{ar,en}.json`
- Test: `T/Features/RevisionSubmissions/RevisionSubmissionRulesTests.cs`

**Interfaces (Produces):**
```csharp
public sealed record RevisionRange(int FromSurahId, int FromAyah, int ToSurahId, int ToAyah);
public static class RevisionSubmissionRules
{
    public const int NoteMaxLength = 500;
    public static string? NormalizeNote(string? note);               // trim, blank -> null
    public static bool TryValidate(IReadOnlyList<StudentAssignmentRange> homework, RevisionRange range,
        string? note, IReadOnlyList<StudentRevisionDailyLog> sameDay, out Guid rangeId, out string? failureKey);
    public static bool CanSubmit(HomeworkAccessScope scope, StudentAssignment assignment, bool isActivelyEnrolled);
    public static int NextPartNumber(IReadOnlyList<StudentRevisionDailyLog> sameDay); // max + 1, from 1
    public static DateOnly LocalDate(DateTime utc, string? halaqaTimeZoneId, string? studentTimeZoneId);
    public static bool IsUniqueViolation(DbUpdateException ex);
}
```
New resource keys: `RevisionSubmissionNoteTooLong`, `RevisionSubmissionAyahInvalid`, `RevisionSubmissionRangeOrderInvalid`, `RevisionSubmissionRangeOutsideHomework`, `RevisionSubmissionDuplicate`, `RevisionSubmissionNotAllowed`.

- [ ] **Step 1: Write failing tests** (homework fixture: one range Surah 2:1 → 3:20)

| Test | Assert |
|---|---|
| `Valid_range_resolves_range_id` | 2:1–2:20 → true, `rangeId` = fixture id |
| `Ayah_zero_or_past_surah_end_is_refused` | 2:0–2:5 and 2:1–2:287 → `RevisionSubmissionAyahInvalid` |
| `Unknown_surah_is_refused_without_throwing` | surah 0 and 115 → `RevisionSubmissionAyahInvalid` |
| `Reversed_range_is_refused` | 2:10–2:5 → `RangeOrderInvalid` |
| `Range_outside_homework_is_refused` | 3:10–3:30 → `RangeOutsideHomework` |
| `Identical_range_same_day_is_duplicate` | same four numbers in `sameDay` → `Duplicate` |
| `Overlapping_range_is_allowed` | 2:1–2:30 with 2:1–2:20 in `sameDay` → true |
| `Note_over_500_is_refused`, `Blank_note_becomes_null` | 501 chars → `NoteTooLong`; `"  "` → null |
| `CanSubmit_requires_open_revision_own_scope_and_enrollment` | true: own student, linked parent. false: Done, Cancelled, Memorization, other student, teacher, admin, `isActivelyEnrolled=false` |
| `NextPartNumber` | empty → 1; parts 1,3 → 4 |
| `LocalDate_uses_halaqa_then_student_then_utc` | `2026-11-27T22:30Z`: `Africa/Cairo` → 11-28; null halaqa + `America/New_York` → 11-27; both null → 11-27 |

- [ ] **Step 2:** `dotnet test Tests/Alforqan.Core.Tests --filter RevisionSubmissionRules` → FAIL (type missing).
- [ ] **Step 3:** Implement. Check ayahs first with `SardCheckpointHelper.LastAyahNumber` (guard surah 1–114), then note, order (`SessionEvaluationProgressHelper.CompareQuranPosition`), containment (exactly one range matches `SessionEvaluationRevisionHelper.SegmentWithinMaster`), duplicate. Local date via `StudentTimeZoneHelper.GetLocalDate`. Copy `CanSubmit` and `IsUniqueViolation` logic from the `DailyRevision` helpers (do not reference them; they are deleted in Task 4). Add keys with Arabic and English text.
- [ ] **Step 4:** Same command → PASS. `git status`.

### Task 2: "Mine" and submit endpoints

**Files:**
- Create under `B/Alforqan.Core/Features/RevisionSubmissions/`: `Shared/RevisionSubmissionDtos.cs`, `Helpers/RevisionSubmissionLoader.cs`, `Queries/GetMyRevisionHomeworkQuery.cs`, `Commands/SubmitRevisionCommand.cs`
- Create: `B/Alforqan.Api/Controllers/RevisionSubmissions/RevisionSubmissionsController.cs`
- Test: `T/Features/RevisionSubmissions/RevisionSubmissionMappingTests.cs`

**Interfaces:**
```csharp
public sealed record RevisionRangeDto(int FromSurahId, int FromAyah, int ToSurahId, int ToAyah);
public sealed record RevisionSubmissionDto(Guid Id, DateOnly Date, DateTime SubmittedOn,
    int FromSurahId, int FromAyah, int ToSurahId, int ToAyah, string? Note);
public sealed record RevisionHomeworkDto(Guid AssignmentId, Guid HalaqaId, string HalaqaName, string? HalaqaTimeZoneId,
    Guid StudentId, string StudentName, List<RevisionRangeDto> Ranges, List<RevisionSubmissionDto> Submissions);
public sealed class SubmitRevisionDto { int FromSurahId; int FromAyah; int ToSurahId; int ToAyah; string? Note; } // properties
public record GetMyRevisionHomeworkQuery(HomeworkAccessScope Scope) : IRequest<GenericResponse<List<RevisionHomeworkDto>>>;
public record SubmitRevisionCommand(Guid AssignmentId, SubmitRevisionDto Input, string ActingUserId, HomeworkAccessScope Scope)
    : IRequest<GenericResponse<RevisionHomeworkDto>>;
// Helpers
public static RevisionHomeworkDto RevisionSubmissionLoader.Map(StudentAssignment a, IEnumerable<StudentRevisionDailyLog> logs);
public static RevisionSubmissionDto RevisionSubmissionLoader.MapSubmission(StudentRevisionDailyLog log);
```
Routes (`API/V01/RevisionSubmissions`, policy `SubmitRevisionClaim`): `GET mine`; `POST {assignmentId:guid}` (JSON body). Controller shape and `UserId` / scope resolution as in `DailyRevisionController` (`HomeworkAccessHelper.ResolveScopeAsync`).

- [ ] **Step 1: Failing tests:** `Map_orders_ranges_by_sort_order`; `Map_orders_submissions_newest_first`; `MapSubmission_marks_submitted_on_as_utc` (`DateTimeKind.Utc`).
- [ ] **Step 2:** Run filter `RevisionSubmissionMapping` → FAIL.
- [ ] **Step 3:** Implement. `mine`: only `Student` (own id) and `Parent` (`LinkedStudentIds`) scopes, others get an empty list; revision, `Open`, active `HalaqaStudents` enrollment, halaqa not deleted. Submit: 404 unknown assignment; 403 when `CanSubmit` is false; 400 with the failure key; set `RevisionDate = LocalDate(UtcNow, …)`, `PartNumber`, `AssignmentRangeId`, `SubmittedByUserId`, `SubmittedByRole` (Parent → Guardian), `SubmittedOn`; on `IsUniqueViolation` return 400 `RevisionSubmissionDuplicate`; success returns the refreshed `RevisionHomeworkDto`.
- [ ] **Step 4:** `dotnet test Tests/Alforqan.Core.Tests --filter RevisionSubmission` → PASS; `dotnet build Alforqan.sln` → 0 errors. `git status`.

Until Task 4's migration is applied, inserts leave the old non-null columns at their defaults; that is acceptable on this branch.

### Task 3: Session report endpoint

**Files:**
- Create: `…/RevisionSubmissions/Helpers/RevisionSessionReportBuilder.cs`, `Queries/GetRevisionSessionReportQuery.cs`
- Modify: the DTO file and controller from Task 2
- Test: `T/Features/RevisionSubmissions/RevisionSessionReportBuilderTests.cs`

**Interfaces:**
```csharp
public sealed record RevisionReportRowDto(Guid StudentId, string StudentName, bool HasHomework,
    List<RevisionRangeDto> HomeworkRanges, List<RevisionSubmissionDto> Submissions);
public sealed record RevisionSessionReportDto(Guid SessionId, DateOnly SessionDate, string? HalaqaTimeZoneId,
    List<DateOnly> Dates, List<RevisionReportRowDto> Students);
public static class RevisionSessionReportBuilder
{
    public static List<DateOnly> Dates(DateOnly sessionDate);          // ascending, 4 items
    public static StudentAssignment? SelectHomework(IEnumerable<StudentAssignment> studentRevision,
        Guid sessionId, DateTime sessionInstantUtc);
    public static List<RevisionReportRowDto> BuildRows(IReadOnlyList<(Guid Id, string Name)> roster,
        IReadOnlyList<StudentAssignment> assignments, IReadOnlyList<StudentRevisionDailyLog> logs,
        Guid sessionId, DateTime sessionInstantUtc, DateOnly sessionDate);
}
public record GetRevisionSessionReportQuery(Guid SessionId, string ActingUserId)
    : IRequest<GenericResponse<RevisionSessionReportDto>>;
```
Route `GET session/{sessionId:guid}`, policy `ViewSubmissionsClaim`.

- [ ] **Step 1: Failing tests**

| Test | Assert |
|---|---|
| `Dates_are_three_days_back_plus_session_day` | 11-27 → 24, 25, 26, 27 |
| `Homework_targeting_this_session_wins_even_when_done` | Done with `SessionId == session` chosen over another Open |
| `Falls_back_to_open_homework_created_before_session` | chosen |
| `Ignores_cancelled_assigned_here_and_created_later` | each alone → null; old Done for another session → null |
| `Submissions_filtered_to_window` | logs on 11-23 and 11-28 excluded |
| `Submissions_to_homework_assigned_at_this_session_excluded` | excluded |
| `Rows_order_nothing_sent_then_sent_then_no_homework` | order, each group by name |

- [ ] **Step 2:** Run filter `RevisionSessionReport` → FAIL.
- [ ] **Step 3:** Implement. `SelectHomework`: revision, not Cancelled, `AssignedFromSessionId != sessionId`; first `SessionId == sessionId` (newest), else newest `Open` with `CreatedOn <= sessionInstantUtc`. Handler: 404 missing/deleted session; 403 unless `CanManageHalaqaSessionForSessionAsync` or `CanEvaluateHalaqaSessionForSessionAsync`; 400 (`BadRequestIfSessionDetailsNotOpenAsync`) when not started; roster via `HalaqaLiveEnrollmentQueryHelper.WhereLiveStudentEnrollments`; logs by `HalaqaId` and `RevisionDate` in `Dates`.
- [ ] **Step 4:** Filter → PASS; build → 0 errors. `git status`.

### Task 4: Remove the old system and migrate

**Files:** as listed under "Remove" in the spec (backend), plus:
- Modify: `B/Alforqan.Data/Entities/StudentRevisionDailyLogs/StudentRevisionDailyLog.cs`, `Entities/Students/Student.cs`, `Entities/Halaqat/Halaqa.cs`, `B/Alforqan.Infrastructure/Data/AlforqanDbContext.cs`, `HalaqaSessionStartEffects.cs` (comment mentioning the deadline)
- Create: migration `ReplaceDailyRevisionWithSubmissions` in `B/Alforqan.Infrastructure/Migrations/`
- Move: `StudentRevisionDailyLog` stays; rename nothing in the database.
- Delete: `T/Features/DailyRevision/`, `T/Features/RevisionReports/`
- Test: `T/Features/RevisionSubmissions/RevisionSubmissionClaimsTests.cs`

**Interfaces (Produces):** entity keeps `AssignmentId, StudentId, HalaqaId, RevisionDate, PartNumber, AssignmentRangeId, FromSurahId, FromAyah, ToSurahId, ToAyah, StudentNote, SubmittedByUserId, SubmittedByRole, SubmittedOn` and both indexes.

- [ ] **Step 1: Failing test** `Removed_claims_are_gone_and_submit_view_remain`: `TenantClaimsList` types exclude `ManageSubmissionsClaim`, `CorrectDailyRevisionClaim`, `ReviewDailyRevisionClaim`, `ManageDailyRevisionPolicyClaim`; include `SubmitRevisionClaim`, `ViewSubmissionsClaim`; Student and Parent defaults include submit; Teacher defaults include view.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Delete the old features, controllers, services, repos, mappings, entities, enums, DI lines, background service, outcome audio block (and its constructor dependency), PDF daily section and labels, claims, unused resource keys (grep each key before deleting), `wwwroot/revision-daily-audio/`. Fix any other test that references removed types.
- [ ] **Step 4:** `dotnet ef migrations add ReplaceDailyRevisionWithSubmissions --project Alforqan/Alforqan.Infrastructure --startup-project Alforqan/Alforqan.Api`. The diff must contain only: dropped log columns, the two `DailyRevisionRequired` columns, tables `StudentAssignmentSubmissions`, `StudentRevisionSettings`, `StudentDailyRevisionLimits`. Remove anything unrelated that snapshot drift adds. Add SQL deleting the four removed claim types from the tenant user and role claim tables (take table names from the context).
- [ ] **Step 5:** `dotnet test Tests/Alforqan.Core.Tests` → all PASS; `dotnet build Alforqan.sln` → 0 errors.
- [ ] **Step 6:** `dotnet ef migrations script <previous> ReplaceDailyRevisionWithSubmissions --project … --startup-project …`, read it, then apply to a **local copy** database only (never a shared or production connection string; check it first) and confirm the log row count is unchanged. If no local database exists, report that instead.
- [ ] **Step 7:** Grep for `DailyRevision` outside `Migrations/` → only `DailyRevisionReviewed`. `git status`.

### Task 5: Frontend submit screen

**Files:**
- Create: `F/types/revision-submissions.ts` (mirrors the Task 2/3 DTOs in camelCase), `F/features/alforqan/revision-submissions/{revision-submit-page.tsx, revision-range-utils.ts}`
- Modify: `F/app/[locale]/(tenant)/[tenantSlug]/submissions/page.tsx` (render the new page; delete `submissions-list-content.tsx`), `F/lib/api/tenant-client.ts`, `F/features/alforqan/config/tenant-nav.ts`, `F/messages/{ar,en}.json`

**Interfaces (Produces):**
```ts
tenantClient.getMyRevisionHomework(): Promise<GenericResponse<RevisionHomeworkDto[]>>
tenantClient.submitRevision(assignmentId: string, input: SubmitRevisionDto): Promise<GenericResponse<RevisionHomeworkDto>>
clampSliceToHomeworkRange(slice, homework)   // moved unchanged into revision-range-utils.ts
formatRevisionRange(range, surahs, locale): string   // "البقرة 1 – 20", or both surah names when they differ
```

- [ ] **Step 1:** Types, client methods, utils.
- [ ] **Step 2:** Page: loading, error and empty states; picker only when more than one item (label halaqa name, plus student name when the items differ by student); homework-range picker only when several ranges; from/to with `SearchableSelect` + `SurahAyahNumberInput`, limited and clamped to the range; note textarea (max 500); إرسال disabled while pending; on success replace that item and toast; on error show the server message and refetch (homework may have become منجز); history grouped by date with time in the halaqa zone (`formatInHalaqaZone`). `data-testid`: `revsub-picker`, `revsub-submit`, `revsub-history`.
- [ ] **Step 3:** Nav item claim → `SUBMIT_REVISION_CLAIM`.
- [ ] **Step 4:** `npm run typecheck` and `npm run lint` → no new errors (record the baseline before editing). `git status`.

### Task 6: Session report card

**Files:**
- Create: `F/features/alforqan/revision-submissions/revision-session-report.tsx`
- Modify: `F/lib/api/tenant-client.ts`, `F/app/[locale]/(tenant)/[tenantSlug]/halaqat/[id]/sessions/[sessionId]/halaqa-session-detail-content.tsx`, messages

**Interfaces:** `tenantClient.getRevisionSessionReport(sessionId): Promise<GenericResponse<RevisionSessionReportDto>>`; `<RevisionSessionReport sessionId={string} />`.

- [ ] **Step 1:** Component titled `تقارير الحلقة` / "Session reports": per student the homework ranges and four day columns in server order, each cell listing range and time or ✗; "no homework" rows show that label instead; keep server row order. Below `sm`, stack days inside a student card (no horizontal page scroll). `data-testid="revsub-report"`.
- [ ] **Step 2:** Mount as the first card under the heading when `sessionStatus` is live or completed (2 or 3) and the user has `VIEW_SUBMISSIONS_CLAIM`.
- [ ] **Step 3:** `npm run typecheck`, `npm run lint` → no new errors. `git status`.

### Task 7: Remove old frontend

**Files:** the frontend "Remove" list in the spec. In `assignment-detail-content.tsx`, replace `DailyRevisionPanel` with a link button to `/submissions` for an open revision homework when the user has the submit claim.

- [ ] **Step 1:** Delete folders, routes, types, client methods, claim constants, hub card, settings link, `routes.ts` entry, panel usages, message namespaces no longer referenced.
- [ ] **Step 2:** Grep `daily-revision|DailyRevision|dailyRevision|reports/revision|StudentAssignmentSubmission|StudentRevisionSetting|StudentDailyRevisionLimit` → no hits in `F/`.
- [ ] **Step 3:** `npm run build` and `npm run lint` → succeed. `git status`.

### Task 8: Docs and test cases

**Files:**
- Create: `Alforqan-Backend/docs/technical-docs/revision-submissions.md` (endpoints, rules, report selection, deploy notes: backup, deploy both apps together, delete server `revision-daily-audio`)
- Delete: backend `docs/technical-docs/daily-revision-log.md`, `docs/features/revision-reports.md`; frontend `docs/technical/tenant/daily-revision.md` (replace with `revision-submissions.md`)
- Modify: the references listed in the spec
- `Forqan-docs`: mirror backend `docs/`; delete `test-cases/revision-daily/` files covering removed behaviour (keep schedule, session-date, timezone ones); add `test-cases/revision-submissions/{backend,frontend}/…-test-cases.md` with `ALFQ-REVSUB-*` keys in the existing format; update `test-cases/README.md` and other cases that mention removed screens.

- [ ] **Step 1:** Write and edit the docs.
- [ ] **Step 2:** `diff -rq Alforqan-Backend/docs Forqan-docs/docs` → no output.
- [ ] **Step 3:** Grep both docs trees for links to deleted files → none. `git status` in all three repos.

### Task 9: End-to-end check

- [ ] **Step 1:** Run API and frontend against the local database.
- [ ] **Step 2:** In the browser: a student in two halaqat sends different parts; an identical resend is refused; teacher presses Start and sees them in تقارير الحلقة (also at phone width and in Arabic); teacher records the revision result → homework منجز and the student can no longer send; reopening the old session still shows its report; a new homework reopens sending.
- [ ] **Step 3:** Report what passed, what failed and anything not run.
