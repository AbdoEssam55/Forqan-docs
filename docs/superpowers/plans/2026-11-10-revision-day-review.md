# Revision Day Review Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Teachers/admins can accept, partially accept or refuse each submitted part of a daily revision day; refusals notify the student and allow (or forbid) a retry, and a day can hold several parts.

**Architecture:** Extend `StudentRevisionDailyLog` with `PartNumber` and review fields (unique index becomes assignment+date+part). Pure rule helpers (`DailyRevisionReviewRules`) hold all decisions and are unit-tested; the report builder aggregates parts into a day status; a new MediatR review command and a changed upsert command use those helpers. Frontend repo gets matching UI after the backend ships.

**Tech Stack:** .NET / EF Core / MediatR / xUnit (backend, `Alforqan-Backend`); Next.js + next-intl + TanStack Query (frontend, `Alforqan-Frontend`).

**Spec:** `docs/superpowers/specs/2026-11-10-revision-day-review-design.md`

## Global Constraints

- All async methods take `CancellationToken cancellationToken = default` last and propagate it (AGENTS.md).
- Data annotations over Fluent API; interfaces updated with implementations; services/builders never inject `DbContext` (existing handlers here inject `AlforqanDbContext` directly; follow that file's pattern, do not refactor it).
- After adding the migration run `dotnet ef database update --project Alforqan.Infrastructure --startup-project Alforqan.Api` from `Alforqan/`.
- Decisions: `Accept=0, AcceptPartial=1, Refuse=2, RefuseFinal=3`. `RefuseFinal` only when `revisionDate < student today`. Note max length 500. Review claim name `ReviewDailyRevisionClaim`.
- New `DailyRevisionDayStatus` values are appended: `Accepted=5, PartiallyAccepted=6, Refused=7, RefusedFinal=8`. Existing values never change.
- New text goes in both `Alforqan.Api/Localization/en.json` and `ar.json` (backend) and `src/messages/en.json` / `ar.json` (frontend).
- Do not commit unless the user asks; "Commit" steps below mean "stage and ask".

## Review Focus

- A teacher partially accepts the middle of a range (remainder is two pieces); the student can re-send either piece as its own part.
- Review of a part twice (double-click / two teachers): second call must fail, not overwrite.
- Student replaces a `Refused` part while a `Pending` part for the same day does not exist: no duplicate part numbers (race on `PartNumber`).
- A `Refused` part on a day that later falls outside the window (next session passed): student cannot retry.
- Accepted range equal to the submitted range, or outside it, or reversed (mushaf order for from-end revisions).

---

## File Structure

- `Alforqan.Data/Enums/DailyRevisionReviewStatus.cs` (new) – review status enum.
- `Alforqan.Data/Entities/StudentRevisionDailyLogs/StudentRevisionDailyLog.cs` – new columns, new index.
- `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionReviewRules.cs` (new) – pure review/eligibility/aggregation rules.
- `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionCoverageHelper.cs` – effective slices.
- `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionDayStatus.cs`, `DailyRevisionReportBuilder.cs`, `Shared/DailyRevisionDtos.cs` – parts, aggregate status, flags.
- `Alforqan.Core/Features/DailyRevision/Commands/DailyRevisionMediators.cs` – upsert changes; `ReviewDailyRevisionCommand` goes in a new file `ReviewDailyRevisionCommand.cs` in the same folder to keep this file from growing.
- `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionNotificationHelper.cs` (new).
- `Alforqan.Api/Controllers/DailyRevision/DailyRevisionController.cs` – review endpoint, audio `partNumber`.
- Claim wiring: `TenantPoliciesHelper.cs`, `SharedResourcesKeys.cs`, `AuthorizationRoleService.cs`, `AuthorizationUserService.cs`, `en.json`, `ar.json`.
- Tests in `Tests/Alforqan.Core.Tests/Features/DailyRevision/`.

---

### Task 1: Data model and migration

**Files:**
- Create: `Alforqan.Data/Enums/DailyRevisionReviewStatus.cs`
- Modify: `Alforqan.Data/Entities/StudentRevisionDailyLogs/StudentRevisionDailyLog.cs`
- Modify: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionSchemaTests.cs`
- Create: migration `AddDailyRevisionReviewAndParts` under `Alforqan.Infrastructure/Migrations`

**Interfaces:**
- Produces: `enum DailyRevisionReviewStatus : byte { Pending = 0, Accepted = 1, PartiallyAccepted = 2, Refused = 3, RefusedFinal = 4 }` (namespace `Alforqan.Data.Enums`); on `StudentRevisionDailyLog`: `int PartNumber` (default 1), `DailyRevisionReviewStatus ReviewStatus`, `int? AcceptedFromSurahId, AcceptedFromAyah, AcceptedToSurahId, AcceptedToAyah`, `string? ReviewedByUserId` (`[StringLength(450)]`), `DateTime? ReviewedOn`, `string? ReviewNote` (`[StringLength(500)]`).

- [ ] **Step 1: Write failing tests** in `DailyRevisionSchemaTests.cs`: replace `Entity_has_unique_index_on_assignment_and_date` with `Entity_has_unique_index_on_assignment_date_and_part` asserting an `IndexAttribute` whose `PropertyNames` are exactly `[AssignmentId, RevisionDate, PartNumber]` and `IsUnique`; add `Review_status_values_match_spec` asserting `Pending=0, Accepted=1, PartiallyAccepted=2, Refused=3, RefusedFinal=4`.
- [ ] **Step 2:** Run `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionSchemaTests`. Expected: FAIL (compile error: enum missing).
- [ ] **Step 3: Implement** the enum and entity members above; change the `[Index]` attribute to `[Index(nameof(AssignmentId), nameof(RevisionDate), nameof(PartNumber), IsUnique = true)]`. `PartNumber` default `1` in the property initializer.
- [ ] **Step 4:** Run the same test command. Expected: PASS.
- [ ] **Step 5:** From `Alforqan/`: `dotnet ef migrations add AddDailyRevisionReviewAndParts --project Alforqan.Infrastructure --startup-project Alforqan.Api`. Open the generated file and confirm it drops the old unique index, creates the 3-column one, adds the new columns with `PartNumber` default 1 and `ReviewStatus` default 0 (existing rows become part 1 / Pending). Then `dotnet ef database update --project Alforqan.Infrastructure --startup-project Alforqan.Api`.
- [ ] **Step 6:** Commit (`Add review fields and parts to daily revision logs`).

---

### Task 2: Pure review rules

**Files:**
- Create: `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionReviewRules.cs`
- Modify: `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionDayStatus.cs` (append `Accepted = 5, PartiallyAccepted = 6, Refused = 7, RefusedFinal = 8`)
- Modify: `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionCoverageHelper.cs`
- Test: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionReviewRulesTests.cs`

**Interfaces:**
- Consumes: `DailyRevisionSlice(int FromSurahId, int FromAyah, int ToSurahId, int ToAyah)`, `SessionEvaluationRevisionHelper.SegmentWithinMaster(...)` and `NormalizeMushafRange(...)` (already used by `DailyRevisionCoverageHelper`), `StudentRevisionDailyLog`.
- Produces (all `public static` on `DailyRevisionReviewRules`; `enum DailyRevisionReviewDecision : byte { Accept = 0, AcceptPartial = 1, Refuse = 2, RefuseFinal = 3 }` declared in the same file):
  - `bool TryValidateReview(DailyRevisionReviewDecision decision, DateOnly revisionDate, DateOnly studentToday, DailyRevisionReviewStatus currentStatus, DailyRevisionSlice submitted, DailyRevisionSlice? accepted, string? note, out string? errorKey)` – error keys are new `SharedResourcesKeys.DailyRevisionReview*` constants (`ReviewAlreadyDone`, `ReviewFinalNeedsPastDay`, `ReviewPartialRangeInvalid`, `ReviewNoteTooLong`).
  - `DailyRevisionReviewStatus ToStatus(DailyRevisionReviewDecision decision)`.
  - `DailyRevisionSlice? EffectiveSlice(StudentRevisionDailyLog log)` – `null` for Refused/RefusedFinal; accepted slice for PartiallyAccepted; submitted slice otherwise.
  - `DailyRevisionDayStatus AggregateDayStatus(IReadOnlyList<StudentRevisionDailyLog> parts)` – priority in spec "Day status".
  - `bool CanSubmitForDate(DateOnly date, DateOnly studentToday, bool dateInWindow, IReadOnlyList<StudentRevisionDailyLog> partsOfDate)` – true when `date == studentToday && dateInWindow`, or `date < studentToday && dateInWindow` and some part is Refused or PartiallyAccepted.
  - `StudentRevisionDailyLog? FindOpenPart(IReadOnlyList<StudentRevisionDailyLog> partsOfDate)` – the Pending or Refused part, else null.
  - `int NextPartNumber(IReadOnlyList<StudentRevisionDailyLog> partsOfDate)` – max + 1, or 1.
- `DailyRevisionCoverageHelper`: add `List<DailyRevisionSlice> EffectiveSlices(IEnumerable<StudentRevisionDailyLog> logs, Guid? excludeLogId = null)`; change `SlicesExcludingDate` callers later (Task 5) to use it.

- [ ] **Step 1: Write failing tests** (xUnit, `[Trait("Key", "ALFQ-REVDAY-REV-0NN")]` like siblings), named and asserting:
  - `Final_refusal_same_day_is_rejected` (decision RefuseFinal, date == today → false, key `ReviewFinalNeedsPastDay`)
  - `Final_refusal_past_day_is_allowed`
  - `Partial_accept_requires_range_strictly_inside_submitted` (accepted == submitted → false; outside → false; inside, smaller → true)
  - `Partial_accept_middle_of_range_is_valid` (submitted 2:1–2:50, accepted 2:10–2:30 → true)
  - `Review_of_already_reviewed_part_is_rejected` (currentStatus != Pending → `ReviewAlreadyDone`)
  - `Note_over_500_chars_is_rejected`
  - `Effective_slice_refused_is_null_partial_is_accepted_range_pending_is_submitted`
  - `Aggregate_status_follows_priority_order` (cases: Pending+Accepted → Delivered; Refused+Accepted → Refused; Accepted+Accepted → Accepted; PartiallyAccepted+Accepted → PartiallyAccepted; RefusedFinal alone → RefusedFinal; RefusedFinal+Accepted → PartiallyAccepted)
  - `Can_submit_past_date_only_with_refused_or_partial_part`
  - `Open_part_is_pending_or_refused_and_next_part_number_increments`
- [ ] **Step 2:** `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionReviewRulesTests`. Expected: FAIL (types missing).
- [ ] **Step 3: Implement** the signatures above plus the three `SharedResourcesKeys` constants and their en/ar strings in `Alforqan.Api/Localization/*.json`. Range containment uses `SegmentWithinMaster(accepted…, submitted…)`; "strictly smaller" means normalized ranges differ. Note length: `note.Trim().Length > 500` → `ReviewNoteTooLong`.
- [ ] **Step 4:** Re-run the filter. Expected: PASS. Also run `dotnet test Tests/Alforqan.Core.Tests` to confirm nothing else broke.
- [ ] **Step 5:** Commit (`Add daily revision review rules`).

---

### Task 3: Report builder, DTOs and coverage with parts

**Files:**
- Modify: `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionReportBuilder.cs`
- Modify: `Alforqan.Core/Features/DailyRevision/Shared/DailyRevisionDtos.cs`
- Test: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionReportBuilderTests.cs` (extend; existing calls to `Build` must keep compiling)

**Interfaces:**
- Consumes: Task 2 helpers.
- Produces:
  - `DailyRevisionReportBuilder.Build(..., bool hasCorrectClaim, bool hasReviewClaim = false)` (new optional last parameter).
  - New `DailyRevisionPartDto { Guid LogId; int PartNumber; DailyRevisionDayStatus Status; int FromSurahId, FromAyah, ToSurahId, ToAyah; int? AcceptedFromSurahId, AcceptedFromAyah, AcceptedToSurahId, AcceptedToAyah; RevisionListenerRelation ListenerRelation; string? ListenerName; bool HasAudio; int? AudioDurationSeconds; DateTime SubmittedOn; string? ReviewNote; DateTime? ReviewedOn; bool IsCorrected }`.
  - `DailyRevisionDayItemDto` gains `IReadOnlyList<DailyRevisionPartDto> Parts` and `bool CanRetry`; its existing fields come from the latest part. `DailyRevisionReportDto` gains `bool CanReview` (= `hasReviewClaim` && assignment Open && Revision type).
  - `BuildWindow` status inputs: build the explicit-status dictionary from `AggregateDayStatus(partsOfDate)` per date (replaces the current `ToDictionary(l => l.RevisionDate)` which would throw on duplicate dates).
  - `IsHomeworkFullyCovered` uses `EffectiveSlices(logs)`.
  - `CanSubmit` for today: day status `Due`, `Delivered` or `Refused`, or `PartiallyAccepted` (remainder). `DayItemDto.CanRetry` = day has a Refused or PartiallyAccepted part, in window, assignment Open, and scope can submit.

- [ ] **Step 1: Write failing tests** in `DailyRevisionReportBuilderTests`: `Two_parts_same_date_do_not_throw_and_report_both`; `Day_status_is_refused_when_one_part_refused`; `Refused_part_adds_no_coverage_so_homework_not_fully_covered`; `Partially_accepted_part_covers_only_accepted_slice`; `Can_review_true_only_with_claim_on_open_revision_assignment`; `Can_retry_false_for_refused_day_outside_window`. Reuse the existing helper in that test file that builds an assignment/halaqa.
- [ ] **Step 2:** `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionReportBuilderTests`. Expected: new tests FAIL.
- [ ] **Step 3: Implement** the changes listed. Group logs with `GroupBy(l => l.RevisionDate)`; order parts by `PartNumber`.
- [ ] **Step 4:** Run the filter, then the full test project. Expected: PASS.
- [ ] **Step 5:** Commit (`Aggregate daily revision parts in the report`).

---

### Task 4: Review claim, command and endpoint

**Files:**
- Modify: `Alforqan.Shared/HelperClasses/TenantPoliciesHelper.cs`, `Alforqan.Shared/Resources/SharedResourcesKeys.cs`, `Alforqan.Service/Implementation/Identity/Authorization/AuthorizationRoleService.cs`, `AuthorizationUserService.cs`, `Alforqan.Api/Localization/en.json`, `ar.json`
- Create: `Alforqan.Core/Features/DailyRevision/Commands/ReviewDailyRevisionCommand.cs`
- Modify: `Alforqan.Api/Controllers/DailyRevision/DailyRevisionController.cs`, `DailyRevisionAccessHelper.cs`
- Test: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionReviewCommandTests.cs`

**Interfaces:**
- Consumes: Task 2 rules, Task 3 report builder.
- Produces:
  - `TenantPoliciesHelper.ReviewDailyRevisionClaim = "ReviewDailyRevisionClaim"`, added to the `TenantClaimGroup.Submissions` list and to every place `CorrectDailyRevisionClaim` appears (grep it; mirror each occurrence, including localized labels "Review daily revision" / "مراجعة تسميع المراجعة اليومية"). Also find where default role claims are seeded (grep `SubmitRevisionClaim`/`ViewSubmissionsClaim` in Infrastructure seeding) and grant the new claim to Admin and Teacher.
  - `DailyRevisionAccessHelper.HasReviewDailyRevisionClaim(IHttpContextAccessor)` (same shape as the correct-claim helper).
  - `public class ReviewDailyRevisionDto { Guid LogId; DailyRevisionReviewDecision Decision; DailyRevisionSlice-like fields AcceptedFromSurahId, AcceptedFromAyah, AcceptedToSurahId, AcceptedToAyah (nullable ints); string? Note }` in `DailyRevisionDtos.cs`.
  - `public record ReviewDailyRevisionCommand(Guid AssignmentId, ReviewDailyRevisionDto Input, string ActingUserId) : IRequest<GenericResponse<DailyRevisionReportDto>>` and its handler `ReviewDailyRevisionCommandHandler` (constructor: `AlforqanDbContext db, IHttpContextAccessor http, INotificationRealtimePublisher publisher`).
  - Endpoint `[Authorize(Policy = TenantPoliciesHelper.ReviewDailyRevisionClaim)] [HttpPost("{assignmentId:guid}/review")] Review(Guid assignmentId, [FromBody] ReviewDailyRevisionDto input, CancellationToken cancellationToken = default)`.
  - `GetDailyRevisionQuery` gains `bool HasReviewClaim`; controller `GetReport` passes it.

Handler behavior: load context with `requireOpen: true` and the resolved scope (teacher must pass `CanReadAssignmentAsync`; Parent/Student scopes are rejected 403 even with the claim); find the part by `LogId` within the assignment (404 otherwise); call `TryValidateReview`; set `ReviewStatus`, accepted columns (partial only, else null), `ReviewedByUserId`, `ReviewedOn = UtcNow`, `ReviewNote`; for `Accept` leave accepted columns null. `SaveChangesAsync`. Re-check status inside the same save using a `Where(l => l.Id == id && l.ReviewStatus == Pending)` conditional update (`ExecuteUpdateAsync`) so a double review fails with `ReviewAlreadyDone`. Notifications are wired in Task 6 (leave a call site comment-free: Task 6 adds the call).

- [ ] **Step 1: Write failing tests** for the pure parts of this task that are testable without a database: `Review_claim_constant_is_registered_in_submissions_group` (assert `TenantPoliciesHelper` group list contains it) and `Has_review_claim_reads_true_claim_only`. Handler behavior is covered by Task 7's integration-style tests; here only add the DTO validation tests that don't need a DB.
- [ ] **Step 2:** Run `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionReviewCommandTests`. Expected: FAIL.
- [ ] **Step 3: Implement** everything in the Files/Interfaces lists. Add XML `<summary>` and `[ProducesResponseType]` on the new action (AGENTS.md).
- [ ] **Step 4:** `dotnet build Alforqan.sln` then run the filter. Expected: build OK, tests PASS.
- [ ] **Step 5:** Commit (`Add review endpoint and claim for daily revision`).

---

### Task 5: Student submit with parts and retry

**Files:**
- Modify: `Alforqan.Core/Features/DailyRevision/Commands/DailyRevisionMediators.cs` (`UpsertDailyRevisionCommandHandler`, `CorrectDailyRevisionCommandHandler`, `StreamDailyRevisionAudioQuery`)
- Modify: `Alforqan.Core/Features/DailyRevision/Shared/DailyRevisionDtos.cs` (`UpsertDailyRevisionDto.RevisionDate` nullable `DateOnly?`; `CorrectDailyRevisionDto` keeps its required `RevisionDate` — resolve the property clash by making the Upsert one a new member named `RevisionDate` only on `UpsertDailyRevisionForm`/`UpsertDailyRevisionDto` and changing `CorrectDailyRevisionDto` to declare its own `new DateOnly RevisionDate`; simpler alternative the implementer may pick: stop inheriting and give Correct its own fields)
- Modify: `DailyRevisionController.cs` (`StreamAudio` gains `[FromQuery] int? partNumber`)
- Test: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionSubmitPartsTests.cs`

**Interfaces:**
- Consumes: `FindOpenPart`, `NextPartNumber`, `CanSubmitForDate`, `EffectiveSlices`.
- Produces: `StreamDailyRevisionAudioQuery(Guid AssignmentId, DateOnly? RevisionDate, int? PartNumber, string ActingUserId, HomeworkAccessScope Scope)` (new third parameter).

Behavior: Upsert computes `targetDate = Input.RevisionDate ?? studentToday`. Require the date in the report window and `CanSubmitForDate(...)`, else `DailyRevisionDayNotSubmittable`. The same-local-day expiry check applies only when `targetDate == studentToday`. The slice overlap check uses `EffectiveSlices(ctx.Logs, excludeLogId: openPart?.Id)`. If `FindOpenPart` returns a part, replace it in place: delete its audio file with `_audio.DeleteFileIfExists` and clear `AudioRelativePath/AudioStoredAt/AudioDurationSeconds` *before* applying new audio, reset `ReviewStatus = Pending`, review columns to null. Otherwise add a new row with `PartNumber = NextPartNumber(...)`. Correct handler uses `EffectiveSlices(ctx.Logs)`; audio stream picks the requested part, else the highest `PartNumber` for the date.

- [ ] **Step 1: Write failing tests** against the pure helpers as composed by this task (no DB): `Retry_on_past_date_without_refused_or_partial_part_is_not_submittable`; `Replacing_open_part_reuses_part_number_new_part_increments`; `Overlap_check_ignores_replaced_part_but_counts_accepted_slice`. If a handler-level test needs a DbContext, use EF Core InMemory only if the test project already references it (check `Alforqan.Core.Tests.csproj`); otherwise keep tests at helper level and verify the handler through Task 7's manual API check.
- [ ] **Step 2:** Run `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionSubmitPartsTests`. Expected: FAIL.
- [ ] **Step 3: Implement** the behavior above.
- [ ] **Step 4:** `dotnet build Alforqan.sln`, then the full test project. Expected: PASS. Existing `DailyRevisionSubmit*` and `AudioReplace` tests must still pass.
- [ ] **Step 5:** Commit (`Support parts and retry when submitting daily revision`).

---

### Task 6: Student and parent notifications

**Files:**
- Create: `Alforqan.Core/Features/DailyRevision/Helpers/DailyRevisionNotificationHelper.cs`
- Modify: `ReviewDailyRevisionCommand.cs` (call the helper after a successful save)
- Possibly modify: `Alforqan.Data/Enums` notification type enum (`TenantNotificationType`) — add `DailyRevisionReviewed` if the existing values do not fit; if added, EF stores it as a number/string, so check whether a migration is needed (run `dotnet ef migrations has-pending-model-changes` equivalent: `dotnet ef migrations add` then delete the empty migration if nothing changed).
- Test: `Tests/Alforqan.Core.Tests/Features/DailyRevision/DailyRevisionNotificationHelperTests.cs`

**Interfaces:**
- Produces: `public static (string TitleEn, string TitleAr, string BodyEn, string BodyAr) DailyRevisionNotificationHelper.BuildMessage(DailyRevisionReviewDecision decision, DateOnly revisionDate, string studentName, string? note, bool retryAllowed, string rangeLabelEn, string rangeLabelAr)` (pure, tested) and `Task SendReviewNotificationsAsync(AlforqanDbContext db, INotificationRealtimePublisher publisher, StudentRevisionDailyLog log, DailyRevisionReviewDecision decision, bool retryAllowed, CancellationToken cancellationToken = default)` (mirrors `HomeworkNotificationHelper.SendHomeworkAssignedNotificationsAsync`: student user + linked parent users, `ReferenceId = log.AssignmentId`, `ReferenceType = nameof(StudentAssignment)`, body ends with the path `/assignments/{assignmentId}`).
- Sent for `Refuse`, `RefuseFinal`, `AcceptPartial`; **not** for `Accept`. Retry sentence included when `retryAllowed` (decision `Refuse` or `AcceptPartial`).

- [ ] **Step 1: Write failing tests**: `Accept_builds_no_message_caller_skips` (helper `ShouldNotify(decision)` false only for Accept); `Refuse_message_includes_date_note_and_retry_sentence`; `Final_refusal_message_has_no_retry_sentence`; `Partial_message_names_accepted_range`; `Arabic_and_English_bodies_both_populated`.
- [ ] **Step 2:** `dotnet test Tests/Alforqan.Core.Tests --filter DailyRevisionNotificationHelperTests`. Expected: FAIL.
- [ ] **Step 3: Implement** and call it from the review handler, wrapped so a notification failure is logged and does not fail the review (the review is already saved).
- [ ] **Step 4:** Run the filter and full project. Expected: PASS.
- [ ] **Step 5:** Commit (`Notify students when a revision day is refused or partially accepted`).

---

### Task 7: PDF labels, docs and API verification

**Files:**
- Modify: `Alforqan.Core/Features/HalaqaSessions/Helpers/SessionEvaluationReportPdfDataBuilder.cs`, `Alforqan.Service/Implementation/Reports/SessionEvaluationReportPdfLabels.cs`, `EvaluationReportPdfGenerator.cs` (status labels for `Accepted`, `PartiallyAccepted`, `Refused`, `RefusedFinal`, en/ar)
- Modify: `docs/technical-docs/daily-revision-log.md`
- Check: `Alforqan.Api/BackgroundServices/DailyRevisionAudioCleanupBackgroundService.cs` and `DailyRevisionAudioCleanupHelper.cs` iterate logs by row, so multiple parts per day need no change; confirm by reading, add a one-line note to the doc.
- Test: extend `DailyRevisionReportBuilderTests` or add `DailyRevisionPdfStatusLabelsTests` asserting every `DailyRevisionDayStatus` value has a label.

- [ ] **Step 1: Write failing test** `Every_day_status_has_en_and_ar_pdf_label`.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3: Implement** labels; update the doc: new `POST .../review`, `PUT` `revisionDate`, parts, new statuses, audio `partNumber`, retry/final rules.
- [ ] **Step 4:** Run `dotnet build Alforqan.sln` and `dotnet test`. Expected: all PASS.
- [ ] **Step 5:** Start the API (`dotnet run --project Alforqan.Api`) and exercise the flow against a dev tenant: submit → partial accept (middle range) → re-send a remainder piece the same day → refuse with retry → retry → verify old audio file is gone from `revision-daily-audio/`. Report what was and wasn't run.
- [ ] **Step 6:** Commit (`Document daily revision review and show new statuses in PDFs`).

---

## Frontend (`Alforqan-Frontend`) — start after Task 7 is verified

Files known from exploration: `src/types/daily-revision.ts`, `src/lib/api/tenant-client.ts` (`getDailyRevisionReport`, `upsertDailyRevision`, `getDailyRevisionAudioBlob`), `src/features/alforqan/daily-revision/{daily-revision-panel.tsx, daily-revision-days-list.tsx, daily-revision-utils.ts, daily-revision-correction-dialog.tsx}`, `src/lib/auth/tenant-claims.ts`, `src/messages/{en,ar}.json` (`tenant.dailyRevision`), `docs/technical/tenant/daily-revision.md`, `e2e/revday` specs. Re-read these before editing; the paths below are the plan, line numbers are not.

### Task 8: Types, client and utils

- [ ] **Step 1:** Extend `types/daily-revision.ts`: day status numeric union gains `5|6|7|8` and string names; add `DailyRevisionPartDto`, `parts`, `canRetry`, report `canReview`; `ReviewDailyRevisionInput { logId; decision: "Accept" | "AcceptPartial" | "Refuse" | "RefuseFinal"; acceptedFromSurahId?…; note? }` (API serializes enums by name).
- [ ] **Step 2:** `tenant-client.ts`: add `reviewDailyRevision(assignmentId, input)` (POST `/DailyRevision/{id}/review`), `revisionDate` and `partNumber` params on `upsertDailyRevision` and `getDailyRevisionAudioBlob`.
- [ ] **Step 3:** `daily-revision-utils.ts`: `normalizeDailyRevisionDayStatus` handles the new values/names; `dailyRevisionStatusLabelKeys` gains `statusAccepted`, `statusPartiallyAccepted`, `statusRefused`, `statusRefusedFinal`; add `REVIEW_DAILY_REVISION_CLAIM = "ReviewDailyRevisionClaim"` to `tenant-claims.ts`.
- [ ] **Step 4:** `npx tsc --noEmit`. Expected: no errors (already used this session; it passed clean at baseline). Commit.

### Task 9: Teacher review UI

- [ ] **Step 1:** New `daily-revision-review-dialog.tsx` with three modes: Accept (confirm), Accept part (range fields clamped to the part's submitted range via `clampSliceToHomeworkRange`; disabled when equal to the full range), Refuse (note textarea max 500; on a day before `report.studentToday` show a radio "Allow retry" / "Final refusal – no resubmission", same-day is retry only).
- [ ] **Step 2:** `daily-revision-days-list.tsx`: render each part (part number, range, accepted range, listener, audio, review note) and, for parts with status Pending when `report.canReview`, Accept / Accept part / Refuse buttons (`data-testid="revday-review-…"`). The existing audio player in the panel is reused per part (`playAudio(date, partNumber)`).
- [ ] **Step 3:** Wire mutation + `invalidate()` in `daily-revision-panel.tsx`, toast on success/error.
- [ ] **Step 4:** Add en/ar strings under `tenant.dailyRevision`. `npx tsc --noEmit`. Commit.

### Task 10: Student retry UI

- [ ] **Step 1:** In the panel, when `day.canRetry` show a Retry button on that day; it sets a `retryDate` state and shows the existing submit form for that date (pre-clamp the picker to the refused part's range, or to the unaccepted remainder for a partially accepted part when it is a single contiguous piece), submitting with `revisionDate`.
- [ ] **Step 2:** Show refused note and status badge colors (red for Refused/RefusedFinal, sky for PartiallyAccepted, emerald for Accepted) in `statusBadgeClass`.
- [ ] **Step 3:** Update `docs/technical/tenant/daily-revision.md`; add Playwright specs under `e2e/revday/` for refuse→retry and partial accept (follow existing spec style; run only if the e2e environment is available and say so if not).
- [ ] **Step 4:** `npx tsc --noEmit`, then verify manually in the browser: teacher refuses, student sees note and Retry, retry replaces the old recording. Commit.

---

## Self-review notes

- Spec coverage: decisions → Tasks 2,4,5; data → 1; day status/aggregation → 2,3; API review/PUT/audio → 4,5; coverage → 2,3,5; notifications → 6; frontend → 8–10; tests → every task; PDF/docs → 7.
- Known risk: `UpsertDailyRevisionDto` / `CorrectDailyRevisionDto` both carry `RevisionDate` (Task 5 note). The handler-level behavior (double-review guard, in-place replacement) has no database-backed test unless the test project already references EF InMemory; Task 7 Step 5 is the verification for it.
