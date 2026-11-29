# Revision submissions (التسليمات) and session report (تقارير الحلقة)

Replaced the daily revision system on 2026-11-27 (design: `docs/superpowers/specs/2026-11-27-revision-submissions-design.md`).
There is no listener, audio, teacher review, admin correction, required-daily policy, deadline or late flag.

## How it works

- A student (or a linked parent) sends the surah/ayah range they revised of an **Open** revision homework, as often
  as they like: all at once or in parts over several days.
- Sending stops only when the homework is no longer Open: the teacher records the revision result in a session
  (status becomes Done, منجز), or the homework is cancelled or replaced. New homework comes from a session as before.
- The teacher sees, on the session page, what each student sent over the three days before the session and the
  session day.

## Table

`StudentRevisionDailyLog` (table `StudentRevisionDailyLogs`), one row per send:
`AssignmentId`, `StudentId`, `HalaqaId`, `RevisionDate` (halaqa-local day it was sent; falls back to the student's
zone, then UTC), `PartNumber` (1, 2, ... within that day), `AssignmentRangeId`, `FromSurahId`, `FromAyah`,
`ToSurahId`, `ToAyah`, `StudentNote` (optional, max 500, plain text), `SubmittedByUserId`, `SubmittedByRole`
(Student / Guardian), `SubmittedOn` (UTC). Unique `(AssignmentId, RevisionDate, PartNumber)`; index
`(HalaqaId, RevisionDate)`.

## API (`RevisionSubmissionsController`, base `API/V01/RevisionSubmissions`)

| Verb | Route | Policy | Result |
|---|---|---|---|
| GET | `mine` | `SubmitRevisionClaim` | The caller's (student) or linked children's (parent) Open revision homework in halaqat they are still actively enrolled in, each with `ranges` and `submissions` (newest first). Other roles get an empty list. |
| POST | `{assignmentId}` | `SubmitRevisionClaim` | Body `{ fromSurahId, fromAyah, toSurahId, toAyah, note }`. Returns the refreshed homework item. |
| GET | `session/{sessionId}` | `ViewSubmissionsClaim` | `{ sessionId, sessionDate, halaqaTimeZoneId, dates[4], students[] }`; each student has `hasHomework`, `homeworkRanges`, `submissions` (only those inside `dates`). |

### Submit rules (`RevisionSubmissionRules`)

Checked in this order; each failure answers 400 with the message for the key:

1. Surah 1-114 and ayah within the surah (`RevisionSubmissionAyahInvalid`).
2. Note at most 500 characters (`RevisionSubmissionNoteTooLong`).
3. Start not after end (`RevisionSubmissionRangeOrderInvalid`).
4. Inside exactly one homework range (`RevisionSubmissionRangeOutsideHomework`).
5. Not the identical range already sent the same day (`RevisionSubmissionDuplicate`). Overlaps and repeats on
   other days are allowed. A double tap that races the unique index also answers `RevisionSubmissionDuplicate`.

403 `RevisionSubmissionNotAllowed` when the homework is not an Open revision homework, the caller is not the student
or a linked parent, or the student is no longer actively enrolled in the halaqa. 404 for an unknown homework.

### Session report rules (`RevisionSessionReportBuilder`)

- Session instant = `StartedAt ?? ScheduledAt`; session date = its halaqa-local date; `dates` = session date minus
  3, 2, 1 and the session date.
- Students = live enrollments of the halaqa.
- Homework per student = the revision homework targeting this session (`SessionId`, even when already Done), else
  the newest Open one created before the session. If the student's revision result was recorded at this session,
  a Done one created before it also counts (it may still point at an earlier session the student missed).
  Cancelled homework and homework assigned **at** this session
  (`AssignedFromSessionId`) are never used, so reopening an old session shows the same report.
- Order: students with homework who sent nothing, then students who sent, then students without homework; each
  group by name.
- Access: anyone who can manage or evaluate that halaqa's sessions (teacher of the halaqa, admin).

## Frontend

- `/{tenant}/submissions` (sidebar التسليمات, needs `SubmitRevisionClaim`): `features/alforqan/revision-submissions/revision-submit-page.tsx`.
- Session page card: `revision-session-report.tsx`, shown while the session is live or completed.

## Claims

Kept: `SubmitRevisionClaim` (Student, Parent by default), `ViewSubmissionsClaim` (Teacher by default; Admin has all).
Removed (and deleted from `AspNetUserClaims` / `AspNetRoleClaims` by the migration): `ManageSubmissionsClaim`,
`CorrectDailyRevisionClaim`, `ReviewDailyRevisionClaim`, `ManageDailyRevisionPolicyClaim`.

## Migration `ReplaceDailyRevisionWithSubmissions`

Drops the listener, audio, correction, review, accepted-range, `IsLate` and `UpdatedOn` columns of
`StudentRevisionDailyLogs`, `Students.DailyRevisionRequired`, `Halaqat.DailyRevisionRequired`, the unused tables
`StudentAssignmentSubmissions`, `StudentRevisionSettings`, `StudentDailyRevisionLimits`, and the removed claims.
Existing rows keep their date, range and note; old refused or late rows now look like ordinary submissions.
The dropped data cannot be restored by `Down()`.

**Deploy:** the API applies migrations on startup, so back up the database before deploying, deploy backend and
frontend together, and delete the `revision-daily-audio` folder on the server afterwards.

## Tests

xUnit: `Tests/Alforqan.Core.Tests/Features/RevisionSubmissions/`.
