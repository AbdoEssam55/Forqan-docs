# Halaqa schedule

1. Entity `HalaqaSchedule`: `DayOfWeek` (0–6), `StartTime`, `EndTime`, `SessionType` (0 memorization, 1 revision, 2 recitation). Unique `(HalaqaId, DayOfWeek)`.
2. `Halaqa.TimeZoneId`: IANA id (e.g. `Asia/Riyadh`). Required on create/update with schedules.
3. Create/update `CreateUpdateHalaqaDto`: `timeZoneId` + `schedules[]` with `dayOfWeek`, `startTime`, `endTime`, `sessionType`.
4. Save replaces all schedule rows for the halaqa via `HalaqaScheduleSyncService`: update halaqa, delete old rows, add new rows, the schedule is a reminder only (no session rows are created from it, see `session-start-window.md`). These are sequential repository calls, **not one database transaction**; if the process dies between delete and add, the halaqa keeps zero schedule rows until it is saved again.
5. Validation: `HalaqaScheduleValidationHelper` — at least one day, valid timezone, no duplicate days, end after start.
6. Claim: `UpdateHalaqaClaim` for editing schedule on existing halaqa (frontend gates schedule UI).
7. Create/edit UI stores halaqa type as `HalaqaType.Memorization` (0) and shows "Memorization and revision" / "حفظ ومراجعة". Narration and Mixed are not offered. Sard halaqat use the sard page.
8. Create/edit UI weekday row is start and end only. `sessionType` is always sent as memorization (0).
