# Education bugs

Ordered list. Fix now only if it blocks the next feature; the rest are cleared in Stage 8.

| ID | Stage | Screen | Steps to reproduce | Severity | Status |
|----|-------|--------|--------------------|----------|--------|
| EDU-B1 | 4 / 5 | Progress report, "time from start to completion" | Open a lesson, come back a day later and finish it: the lesson's time reads about 24 hours | Low | Open. The Stage 4 code stores completion time minus first-open time, so it is elapsed time, not time actually spent. The report label now says exactly that. Real active time needs the lesson screen to report when the student is on it (Stage 8, or a small addition to Stage 6's screen). |
| EDU-B2 | 5 | Student lesson screen on a phone | Open any lesson with the app's "install the app" banner showing: the banner floats over the bottom of the screen and covers the main button ("ابدأ التمارين" / "التالي") | Medium | Mitigated, not removed. The lesson screen now has extra space below its buttons, so they scroll clear of the banner. The banner itself is a global part of the app (not Education) and was left as it is; consider hiding it on student lesson screens in Stage 8. |

