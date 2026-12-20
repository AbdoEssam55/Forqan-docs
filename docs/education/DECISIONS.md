# Education section: decisions

Status as of 2026-12-11. "Answered from code" means I read the repos; "Open" needs Abdo or Omar.

| # | Question | Answer | Source |
|---|----------|--------|--------|
| 1 | Can we add a foundation teacher role with custom permissions? | **Yes, via claims.** Permissions are claims (`TenantPoliciesHelper`), stored per user. System roles are fixed in code, but any user can hold extra claims. Decision: a foundation teacher is a normal **Teacher** given the new `AccessEducationClaim` by an admin. No new role. Only Admin holds it by default (startup seeding tops up Admin users from the role defaults). | Answered from code |
| 2 | Must a fee record link to a halaqa? | **Open for Stage 2+.** Not needed before fees are touched. | Open |
| 3 | Where are images and audio stored? | **Not yet checked** (needed in Stage 5, EDU-012). | Open (code) |
| 4 | Notifications | An `AppNotifications` entity exists, so in-platform notifications are likely usable. Not verified in detail (needed in Stage 5). | Partly answered |
| 5 | Hosting | Production DB host appears in `appsettings.Production.json`; server type, RAM and plan are **not in the code**. Decides polling vs persistent connection (Stage 7). | Open (Abdo) |
| 6 | Foundation students in first 3 months | Open (needed in Stage 8). | Open |
| 7 | Games for foundation students from the start | Open (needed in Stage 6). | Open |
| 8 | Who reviews content before publishing | Open (needed in Stage 5). | Open |
| 9 | Feature-flag rollout | **Decided by Abdo (2026-12-11):** everything built stays visible to admin only; no test server; we test ourselves and show stakeholders after all stages. Implemented as flag + admin-only claim. | Abdo |
| 10 | Order | Student flow first (Abdo's choice in the plan). | Plan |

## Assumptions in the plan that turned out wrong or different

- **Stack:** the backend is ASP.NET Core with EF Core and SQL Server; the frontend is Next.js. Not "Next.js with a relational database".
- **Foundation teacher employee record:** the plan assumes an employee record with no login. In this codebase a `Teacher` row requires a `UserId` (a login) and carries `BaseSalary`. So the foundation teacher is an existing Teacher account plus the claim. Nothing to link, no second record.
- **Feature flags** already exist (host-managed, per tenant, `TenantFeatureFlags`). EDU-007 reuses them with key `Education`; nothing new was invented.
- Test baseline: none to work around (the older failing backend test and the two missing-package type-check messages were cleaned up on 2026-12-20, see `STAGE-5-VERIFICATION.md`).

## How "admin only until the end" is enforced

1. Host sets the per-tenant flag `Education`. While off (or missing) every Education API returns 404 and the sidebar item is absent.
2. `AccessEducationClaim` is in the Admin defaults only. Teacher, Student, Parent and Supervisor defaults do not include it (tested).
3. Pages re-check with the server (`GET /Education/Access`), not just the sidebar.

To give a foundation teacher access later: edit that teacher's claims and add the Education group's access claim.


## Decisions taken while building (2026-12-12)
- **Teacher-to-student link:** a nullable `TeacherUserId` on `EducationEnrollments` (our own table). No link to halaqat, no 12th table.
- **Learner permission:** `LearnEducationClaim` for Student and Parent roles; every learner request is also checked against the student's active Foundation enrollment (parents: only their own linked children).
- **Marking:** exercises are marked on the server; the correct answer is never sent before the student answers.
- **Q3 files (default taken):** local server storage. **Q7 (default):** the same games for foundation content. **Q8 (default):** a reviewed flag on lessons. **Q2:** not built. **Stage 7:** polling, no WebSocket.


## Decisions taken for Stage 5 (2026-12-20)
- **Q3 (answered from code):** media is stored locally. `FileService` writes to `wwwroot/images/...` and `wwwroot/audios/...`, served by `UseStaticFiles`. Stage 5 adds an Education file owner and an audio upload method. Images are resized and re-encoded with SkiaSharp (already a dependency).
- **Exercise kinds (EDU-013):** the plan names none, so Stage 5 keeps multiple choice with an optional image. No `Kind` column.
- **Q8 (review step):** a "reviewed" tick on the lesson that must be set before publish. No separate reviewer role. This needs one new column on `EducationLessons`; the migration is shown to Abdo before any shared or production database.
- **Q4 (notifications), agreed by Abdo:** use the existing in-platform notifications (`AppNotification` and the real-time publisher). Alert the student and linked parents when a level or lesson is assigned or cancelled, not on every edit. No alert to the teacher on completion for now. Arabic wording is reviewed by Abdo, with no English terms inside Arabic sentences. Alerts go only to students with an active Foundation enrollment, with a test.


## Decisions from the owner's addendum (2026-12-20)
- **Scope exclusion:** the platform builds no video and no screen sharing. Teaching stays on Google Meet or Zoom with the teacher sharing her screen. The platform provides the interactive layer only: whiteboard, games, contests. Nobody adds video later without Abdo's decision.
- **Recorded lectures are deferred.** Live sessions only for now (Abdo, 2026-12-20).
- **The memorization (hifz) side is untouched.** The owner said it is fine as it is.
- **Content rights gate (Q11, open):** no Nour Al-Bayan text, images or audio enters the database until Abdo confirms the institute has permission or buys the material. Only the course name "منهج نور البيان" is entered.
- **Course layer:** a course sits above levels (EDU-067), modelled on Aya Kids' separate curricula.
- **Aya Kids finding:** their page says each child has a separate profile with reports on letters and verses, so per-student progress is not our only edge. See `PLAN-ADDENDUM-2026-12-20.md`.
- **Q11 answered (Abdo, 2026-12-20): the institute has permission to use the Nour Al-Bayan material.** Content may now be added; the actual lesson text, pictures and audio come from Moataz's level one (EDU-009c).
- **The hidden rollout is unchanged.** The whole Education section stays behind the `Education` flag and the admin-only claim until the entire plan is finished, and only then is it turned on.
