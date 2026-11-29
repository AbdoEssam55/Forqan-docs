# Revision submissions — Frontend Test Cases

## Metadata

- Layer: frontend
- Related code: `src/features/alforqan/revision-submissions/revision-submit-page.tsx`, `src/features/alforqan/revision-submissions/revision-session-report.tsx`, `src/app/[locale]/(tenant)/[tenantSlug]/submissions/page.tsx`, `src/app/[locale]/(tenant)/[tenantSlug]/halaqat/[id]/sessions/[sessionId]/halaqa-session-detail-content.tsx`
- Related docs: `Alforqan-Frontend/docs/technical/tenant/revision-submissions.md`, `Alforqan-Backend/docs/technical-docs/revision-submissions.md`
- Automation: none (manual)

## Scope

The التسليمات page for students and parents, and the تقارير الحلقة card on the session page.

## Test cases

### التسليمات (student / parent)

| ID | Key | Case | Steps | Expected | Related code |
| --- | --- | --- | --- | --- | --- |
| TC-01 | ALFQ-REVSUB-UI-001 | Verify the sidebar button | 1. Log in as a student. 2. Open the sidebar. | "التسليمات" is shown and opens the page. Teachers without the submit claim do not see it. | `tenant-nav.ts` |
| TC-02 | ALFQ-REVSUB-UI-002 | Verify no halaqa picker with one homework | 1. Student with one open revision homework opens التسليمات. | No picker; halaqa name and homework range shown. | `revision-submit-page.tsx` |
| TC-03 | ALFQ-REVSUB-UI-003 | Verify the halaqa picker with two homeworks | 1. Student in two halaqat, each with open revision homework. 2. Open التسليمات. | Picker (`revsub-picker`) lists both halaqat; switching changes homework and history. | `revision-submit-page.tsx` |
| TC-04 | ALFQ-REVSUB-UI-004 | Verify the parent sees child names | 1. Parent with two children with homework. | Picker shows "child — halaqa". | `revision-submit-page.tsx` |
| TC-05 | ALFQ-REVSUB-UI-005 | Verify the range stays inside the homework | 1. Try to pick a surah or ayah outside the homework range. | Values are clamped back into the range. | `revision-range-utils.ts` |
| TC-06 | ALFQ-REVSUB-UI-006 | Verify sending a part | 1. Narrow the range. 2. Add a note. 3. Press إرسال. | Toast "تم الإرسال."; history shows today with range, time and note; note box cleared. | `revision-submit-page.tsx` |
| TC-07 | ALFQ-REVSUB-UI-007 | Verify a duplicate is refused | 1. Send the same range twice today. | Second shows "أرسلت هذا النطاق اليوم بالفعل." | server message |
| TC-08 | ALFQ-REVSUB-UI-008 | Verify the page after the homework is done | 1. Teacher records the revision result. 2. Student presses إرسال on the open page. | Error shown; list refreshes to the empty state "لا يوجد واجب مراجعة مفتوح". | `revision-submit-page.tsx` |
| TC-09 | ALFQ-REVSUB-UI-009 | Verify no listener or audio fields | 1. Open التسليمات. | Only halaqa, range, note and إرسال; no listener name, relation or recording. | `revision-submit-page.tsx` |
| TC-10 | ALFQ-REVSUB-UI-010 | Verify the assignment page links here | 1. Open an open revision homework from Assignments. | A button "التسليمات" opens the page; the old daily revision panel is gone. | `assignment-detail-content.tsx` |

### تقارير الحلقة (teacher)

| ID | Key | Case | Steps | Expected | Related code |
| --- | --- | --- | --- | --- | --- |
| TC-11 | ALFQ-REVSUB-UI-011 | Verify the card appears when the session starts | 1. Teacher presses Start session now. | Session page opens with "تقارير الحلقة" as the first card (`revsub-report`). | `halaqa-session-detail-content.tsx` |
| TC-12 | ALFQ-REVSUB-UI-012 | Verify the days and cells | 1. Students sent on some of the last three days. | Each student: homework ranges and four day boxes (last one labelled يوم الحلقة); sent boxes list range and time, others "لم يرسل". | `revision-session-report.tsx` |
| TC-13 | ALFQ-REVSUB-UI-013 | Verify students who sent nothing stand out | 1. One student sent nothing. | Listed first with a red border and "لم يرسل شيئاً". Students without homework show "لا يوجد واجب مراجعة" at the end. | `revision-session-report.tsx` |
| TC-14 | ALFQ-REVSUB-UI-014 | Verify phone width | 1. Open the session page at 375 px wide. | Day boxes stack; no horizontal page scroll. | `revision-session-report.tsx` |
| TC-15 | ALFQ-REVSUB-UI-015 | Verify removed screens | 1. Open `/reports/revision` and `/settings/daily-revision`. 2. Check the reports hub and settings menu. | Routes are not found; no revision reports card or daily revision settings link. | removed routes |
