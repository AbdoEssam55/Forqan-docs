# Teacher review of daily revision submissions – design

Date: 2026-11-10. Scope: backend (`Alforqan-Backend`) first, then frontend (`Alforqan-Frontend`).

## Goal

A teacher or admin can act on each day a student submitted in the daily revision log: accept it,
accept only part of it, or refuse it. Refusals notify the student (and linked parents) and may
let the student retry. A retry replaces the old record and deletes its audio.

## Decisions (agreed with the user)

- Decisions: `Accept`, `AcceptPartial`, `Refuse` (retry allowed), `RefuseFinal`.
- **Same calendar day** (`revisionDate == student today`): a refusal always allows retry.
  `RefuseFinal` is rejected by the server for that day.
- **Older day** (`revisionDate < student today`): the teacher chooses `Refuse` (retry allowed) or
  `RefuseFinal` (no resubmission, the day stays uncovered permanently).
- The admin "correct missing day" flow is unchanged. It only works on days with no row, so it
  cannot touch a refused day.
- **Partial accept:** only the accepted slice counts toward coverage. The remainder is uncovered
  and may be sent again that day or any other window day (before the next session) through the
  normal flow. The student and linked parents are notified.
- **A day can hold several parts** (decided 2026-11-10). The unique index changes from
  `(AssignmentId, RevisionDate)` to `(AssignmentId, RevisionDate, PartNumber)`. Part 1 is the
  original submission. This lets the student re-send the unaccepted remainder of a partially
  accepted day on that same day without losing the accepted slice.
- At most one **open part** (`Pending` or `Refused`) exists per day. Submitting for a day that has
  an open part **replaces that part in place**: its audio file is deleted, its review fields are
  reset, and no old record is left. Submitting for a day with no open part creates the next part
  number.
- A day accepts a submission when: it is the student's today and still the same local day; or it is
  an earlier window day that holds a `Refused` or `PartiallyAccepted` part.
- The review endpoint targets a part by `logId`, not by date.
- Plain accept sends no notification. The refusal note is optional.
- Only Teacher and Admin roles review; Parent and Student cannot.

## Data (`StudentRevisionDailyLog`, existing `Entity`, no new table)

Add:

- `PartNumber` (int, default 1)
- `ReviewStatus` enum: `Pending=0, Accepted=1, PartiallyAccepted=2, Refused=3, RefusedFinal=4`
- `AcceptedFromSurahId, AcceptedFromAyah, AcceptedToSurahId, AcceptedToAyah` (nullable)
- `ReviewedByUserId` (string, 450, nullable), `ReviewedOn` (nullable), `ReviewNote` (string, 500, nullable)

Use data annotations. Add a descriptive migration and apply it with
`dotnet ef database update --project Alforqan.Infrastructure --startup-project Alforqan.Api`.

## Day status (`DailyRevisionDayStatus`)

Keep existing values. `Delivered` now means "awaiting review". Append `Accepted=5`,
`PartiallyAccepted=6`, `Refused=7` (retry open), `RefusedFinal=8`. A part's status comes from its
`ReviewStatus` (a `Pending` corrected part keeps `Corrected`). The **day status is aggregated from
its parts** in this priority: any `Pending` part -> Delivered/Corrected; else any `Refused` ->
Refused; else any `PartiallyAccepted` -> PartiallyAccepted; else all `Accepted` -> Accepted; else
(some `RefusedFinal`, rest accepted) -> PartiallyAccepted if anything accepted, otherwise
RefusedFinal.

The day DTO keeps its existing fields, populated from the **latest part** (highest `PartNumber`),
and gains `parts[]` (per part: `logId`, `partNumber`, `status`, submitted range, accepted range,
listener, audio flags, `reviewNote`, `reviewedOn`) and `canRetry`. The report gains `canReview`.
`GET .../audio` gains optional `partNumber` (default: latest part).

## API

`POST API/V01/DailyRevision/{assignmentId}/review`

Body: `logId`, `decision`, optional `acceptedRange`, optional `note` (max 500).

Rules:

- The part must exist in this assignment and be `Pending` (or a corrected part that is `Pending`).
  Already reviewed parts are not reviewed again.
- `AcceptPartial`: range must lie inside the submitted range and be strictly smaller. If it equals
  the submitted range, treat it as `Accept` (or reject with a validation error).
- `RefuseFinal`: only when `revisionDate < student today`.
- Authorization: new review claim for Teacher/Admin; teachers limited to their own halaqa via the
  existing `HomeworkAccessScope`.
- Review of an assignment that is not Open is rejected.

`PUT API/V01/DailyRevision/{assignmentId}` gains optional `revisionDate`. Without it, the date is
the student's today (as now). With it, the date must be inside the window and satisfy the
submission rule in "Decisions". The target part is the day's open part if one exists (replaced in
place: old audio deleted, review fields reset to `Pending`), otherwise a new part with the next
`PartNumber`. A part that is `Accepted`, `PartiallyAccepted` or `RefusedFinal` is never replaced.

## Coverage

- `Refused`, `RefusedFinal` parts contribute no slice.
- `PartiallyAccepted` parts contribute only their accepted slice.
- `Pending` and `Accepted` parts contribute the submitted range, as before.
- Every part of every day is a slice (a day may now contribute several).
- Overlap validation on submit uses these effective slices, so the rejected remainder can be
  re-sent on another day.

## Notifications

On `Refuse`, `RefuseFinal` and `AcceptPartial`, notify the student and linked parents through the
existing notification infrastructure (see `HomeworkNotificationHelper`). Content: date, range
(accepted range for partial), note, and whether a retry is allowed. Strings in `en.json` and
`ar.json`.

## Frontend

- Staff with the review claim see per-day actions: Accept, Accept part, Refuse.
- "Accept part" opens a range picker clamped to the submitted range
  (`clampSliceToHomeworkRange`).
- "Refuse" opens a note field, plus a retry/final choice on older days.
- Students see the status, note and a Retry button on `Refused` days.
- Update en/ar messages, status badges, the evaluation PDF day labels, and docs
  (`docs/technical-docs/daily-revision-log.md`, frontend `docs/technical/tenant/daily-revision.md`).

## Tests (xUnit, `Tests/Alforqan.Core.Tests/Features/DailyRevision/`)

- Review rules: partial-range validation, `RefuseFinal` only on older days, non-reviewable states.
- Retry eligibility and replace: old audio deleted, review fields reset.
- Coverage with refused and partially accepted rows; remainder re-send overlap.
- Report builder statuses and `canReview` / `canRetry`.
- Notification payload for refuse and partial accept.

## Out of scope

Review history or audit trail beyond the latest review, admin override of a final refusal, and
notifications for plain accepts.
