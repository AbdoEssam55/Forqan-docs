# Education bugs

Ordered list. Fix now only if it blocks the next feature; the rest are cleared in Stage 8.

| ID | Stage | Screen | Steps to reproduce | Severity | Status |
|----|-------|--------|--------------------|----------|--------|
| EDU-B1 | 4 / 5 | Progress report, "time from start to completion" | Open a lesson, come back a day later and finish it: the lesson's time reads about 24 hours | Low | Open. The Stage 4 code stores completion time minus first-open time, so it is elapsed time, not time actually spent. The report label now says exactly that. Real active time needs the lesson screen to report when the student is on it (Stage 8, or a small addition to Stage 6's screen). |
