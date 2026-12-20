# Education bugs

Ordered list. Fix now only if it blocks the next feature; the rest are cleared in Stage 8.

| ID | Stage | Screen | Steps to reproduce | Severity | Status |
|----|-------|--------|--------------------|----------|--------|
| (none from Education work yet) | | | | | |

Existing, not caused by Education: backend test `HifzProgressHelperTests.DefaultMemorizationRange_from_end_starts_at_nas_not_fatiha` fails on main.

Existing, not caused by Education, **fixed 2026-12-20** (branch `fix/test-service-provider-race`, cut from `main` in the backend repo, not yet pushed): backend test `ErrorHandlerMiddlewareTests.Unexpected_exception_shows_a_sentence_and_a_reference_never_the_exception_text` failed now and then when the whole suite ran in parallel (about 3 runs in 9). Cause: it and `MistakeHistoryHomeworkScopeTests` both installed a stub into the global `ServiceProviderHelper.Provider`, so one class could replace the other's stub mid-test. Fix: both classes share one xUnit collection and use a per-test scope that restores the previous provider. Afterwards 12 full runs in a row failed only on the Hifz test below.
