# Revision submissions — Backend Test Cases

## Metadata

- Layer: backend
- Related code: `Alforqan/Alforqan.Core/Features/RevisionSubmissions/Helpers/RevisionSubmissionRules.cs`, `Alforqan/Alforqan.Core/Features/RevisionSubmissions/Helpers/RevisionSessionReportBuilder.cs`, `Alforqan/Alforqan.Core/Features/RevisionSubmissions/Commands/SubmitRevisionCommand.cs`, `Alforqan/Alforqan.Core/Features/RevisionSubmissions/Queries/GetRevisionSessionReportQuery.cs`, `Alforqan/Alforqan.Api/Controllers/RevisionSubmissions/RevisionSubmissionsController.cs`
- Related docs: `Alforqan-Backend/docs/technical-docs/revision-submissions.md`
- Automation: `Tests/Alforqan.Core.Tests/Features/RevisionSubmissions/RevisionSubmissionRulesTests.cs`, `RevisionSubmissionMappingTests.cs`, `RevisionSessionReportBuilderTests.cs`, `RevisionSubmissionClaimsTests.cs`

## Scope

`GET mine`, `POST {assignmentId}` and `GET session/{sessionId}` under `API/V01/RevisionSubmissions`, and the migration that replaced daily revision.

## Test cases

### Submit rules

| ID | Key | Case | Steps | Expected | Related code |
| --- | --- | --- | --- | --- | --- |
| TC-01 | ALFQ-REVSUB-SUB-001 | Verify a range inside the homework is accepted | 1. Student with Open revision homework 2:1→3:20. 2. POST 2:1→2:20. | 200; the item lists the new submission dated the halaqa-local day. | `RevisionSubmissionRulesTests.Valid_range_resolves_range_id` |
| TC-02 | ALFQ-REVSUB-SUB-002 | Verify invalid ayah numbers are refused | 1. POST 2:0→2:5. 2. POST 2:1→2:287. 3. POST surah 115. | 400 "The surah or ayah number is not valid." each time. | `Ayah_zero_or_past_surah_end_is_refused`, `Unknown_surah_is_refused_without_throwing` |
| TC-03 | ALFQ-REVSUB-SUB-003 | Verify a reversed range is refused | 1. POST 2:10→2:5. | 400 range order message. | `Reversed_range_is_refused` |
| TC-04 | ALFQ-REVSUB-SUB-004 | Verify a range outside the homework is refused | 1. POST 3:10→3:30. | 400 outside-homework message. | `Range_outside_homework_is_refused` |
| TC-05 | ALFQ-REVSUB-SUB-005 | Verify the same range twice on one day is refused | 1. POST 2:1→2:20. 2. POST it again the same day. | Second answers 400 "You already sent this range today." | `Identical_range_same_day_is_duplicate` |
| TC-06 | ALFQ-REVSUB-SUB-006 | Verify overlapping and repeated ranges are allowed | 1. POST 2:1→2:20. 2. POST 2:1→2:30 the same day. 3. POST 2:1→2:20 the next day. | All succeed. | `Overlapping_range_is_allowed` |
| TC-07 | ALFQ-REVSUB-SUB-007 | Verify sending stops once the homework is Done | 1. Teacher records the revision result (homework becomes منجز). 2. Student POSTs. | 403 "You can't send for this homework; it may already be done." | `CanSubmit_requires_open_revision_own_scope_and_enrollment` |
| TC-08 | ALFQ-REVSUB-SUB-008 | Verify only the student or a linked parent may send | 1. POST as another student, a teacher, an admin. 2. POST as a linked parent. | Others 403; parent 200 with role Guardian. | `CanSubmit_requires_open_revision_own_scope_and_enrollment` |
| TC-09 | ALFQ-REVSUB-SUB-009 | Verify a student removed from the halaqa cannot send | 1. Deactivate the enrollment, keep homework Open. 2. GET mine. 3. POST. | Homework not listed; POST 403. | `CanSubmit_requires_open_revision_own_scope_and_enrollment` |
| TC-10 | ALFQ-REVSUB-SUB-010 | Verify a note over 500 characters is refused | 1. POST with a 501-character note. | 400 note too long. | `Note_over_500_is_refused` |
| TC-11 | ALFQ-REVSUB-SUB-011 | Verify the day uses the halaqa time zone | 1. Halaqa `Africa/Cairo`. 2. POST at 22:30 UTC on 27 Nov. | Submission dated 28 Nov. | `LocalDate_uses_halaqa_then_student_then_utc` |

### Session report

| ID | Key | Case | Steps | Expected | Related code |
| --- | --- | --- | --- | --- | --- |
| TC-12 | ALFQ-REVSUB-REP-001 | Verify the four report days | 1. Start a session on 27 Nov. 2. GET session report. | `dates` = 24, 25, 26, 27 Nov. | `Dates_are_three_days_back_plus_session_day` |
| TC-13 | ALFQ-REVSUB-REP-002 | Verify only sends inside the days are shown | 1. Sends on 23, 25 and 28 Nov. 2. GET report for the 27 Nov session. | Only the 25 Nov send listed. | `Submissions_filtered_to_window` |
| TC-14 | ALFQ-REVSUB-REP-003 | Verify an old session keeps its homework | 1. Record the revision result (Done) and assign new homework at this session. 2. Reopen the session report. | Shows the Done homework and its sends; not the new homework. | `Homework_targeting_this_session_wins_even_when_done`, `Submissions_to_homework_assigned_at_this_session_excluded` |
| TC-15 | ALFQ-REVSUB-REP-004 | Verify row order | 1. Students: some sent nothing, some sent, some have no homework. 2. GET report. | Nothing sent first, then sent, then no homework; each by name. | `Rows_order_nothing_sent_then_sent_then_no_homework` |
| TC-16 | ALFQ-REVSUB-REP-005 | Verify access | 1. GET as the halaqa's teacher. 2. As another teacher. 3. As admin. | 200, 403, 200. | `GetRevisionSessionReportQuery.cs` |
| TC-19 | ALFQ-REVSUB-REP-006 | Verify a student graded after a missed session | 1. Student misses the session the homework targets. 2. At the next session record the revision result. 3. Reload that session's report. | Homework and sends still shown (not "no homework"). | `Homework_done_here_but_targeting_an_earlier_session_is_kept` |

### Claims and migration

| ID | Key | Case | Steps | Expected | Related code |
| --- | --- | --- | --- | --- | --- |
| TC-17 | ALFQ-REVSUB-MIG-001 | Verify removed claims are gone | 1. Open claim management. | No Manage submissions / Correct / Review daily revision / Manage daily revision policy claims; Submit revision and View submissions remain. | `RevisionSubmissionClaimsTests.cs` |
| TC-18 | ALFQ-REVSUB-MIG-002 | Verify old submissions survive the migration | 1. Count `StudentRevisionDailyLogs` before deploy. 2. Deploy. 3. Count again. | Same count; dates, ranges and notes unchanged; listener/audio/review columns gone. | migration `ReplaceDailyRevisionWithSubmissions` |
