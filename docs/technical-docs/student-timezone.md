# Student timezone

1. `Student.ResidenceCountry` (ISO country code) is required on create and edit. This is where the student **lives**, not nationality.
2. `Student.Nationality` is identity only (phone/ID rules). It does not set timezone.
3. `Student.TimeZoneId` (IANA, max 64) is set by `StudentNationalityTimeZoneRules` / `StudentTimeZoneHelper` from **residence country**.
4. Single-zone countries (e.g. SA → `Asia/Riyadh`, AF → `Asia/Kabul`) auto-fill timezone when the client omits it.
5. Multi-zone countries (e.g. US) require an explicit `TimeZoneId` from the country list.
6. Revision submissions are dated in the **halaqa** timezone, falling back to the student timezone (`GetLocalDate(utcNow, timeZoneId)`), never the device clock (see `revision-submissions.md`).
