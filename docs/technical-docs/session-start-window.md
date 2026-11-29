# Session start (on demand)

Sessions are **not** materialized from the weekly schedule. The tutor presses **Start session now** and the halaqa
goes live immediately; there is no start window, no `Scheduled` placeholder row per weekday and no roll-forward
(removed 2026-11-17, commit "Start sessions on demand and flag late daily revision").

1. `POST /HalaqaSessions/halaqa/{halaqaId}/start-now`: starts a live session at once. It reuses a recent live session
   of the same halaqa and carries the last meeting link when none is sent (`HalaqaSessionNowPlanner`,
   `HalaqaSessionStartEffects`). UI: `StartSessionNowButton`, shown on every halaqa regardless of the schedule.
2. Starting attaches the student's open homework to the session (`StudentAssignment.SessionId`) and notifies
   students and parents (`SessionStarted`). The session page then shows تقارير الحلقة: what each student sent of
   their revision homework over the last three days (see `revision-submissions.md`). Revision sending closes when
   the revision result is recorded and the homework becomes Done.
3. The weekly schedule (`HalaqaSchedule`) is a **reminder only**. `SessionWindowBackgroundService` sends one reminder
   per halaqa-local day near the scheduled slot when nothing is live (`Halaqa.LastSessionReminderLocalDate`).
   `SessionStartWindowHelper` and `Halaqa.StartEarlyMinutes` / `StartLateMinutes` (0-180, default 15 / 0) only compute
   that reminder window; they never block a start.
4. `GET /HalaqaSessions/mine` (the tutor's sessions), `GET /HalaqaSessions/mine/halaqat` (tutor board) and `GET /HalaqaSessions/live` (student live list).
5. Admins may still `POST create` a session row (past/manual dates); a teacher cannot. A teacher cannot move a session date.
6. Clock: server UTC converted with `Halaqa.TimeZoneId`.
