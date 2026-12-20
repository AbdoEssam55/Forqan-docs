# Education bugs

Ordered list. Fix now only if it blocks the next feature; the rest are cleared in Stage 8.

| ID | Stage | Screen | Steps to reproduce | Severity | Status |
|----|-------|--------|--------------------|----------|--------|
| (none from Education work yet) | | | | | |

Existing, not caused by Education: backend test `HifzProgressHelperTests.DefaultMemorizationRange_from_end_starts_at_nas_not_fatiha` fails on main.

Existing, not caused by Education (found 2026-12-20): backend test `ErrorHandlerMiddlewareTests.Unexpected_exception_shows_a_sentence_and_a_reference_never_the_exception_text` fails now and then when the whole suite runs in parallel. Cause: it and `MistakeHistoryHomeworkScopeTests` both set the global `ServiceProviderHelper.Provider`, so one can replace it while the other is running. Passes alone. Fix would be to put both classes in one xUnit collection (not done: it is another feature's test).
