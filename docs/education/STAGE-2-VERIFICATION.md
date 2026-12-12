# Stage 2: tracks (EDU-004, EDU-005), verified locally 2026-12-12

Local databases only, fake TEST accounts (`TestFoundationStudent`, `TestQuranStudent`, `TestBothStudent`, `TestQuranTeacher`, `TestFoundationTeacher`).

## API (real tokens)
| Case | Result |
|------|--------|
| Admin reads and enrols a student (Foundation, Quran, second track) | 200, rows correct, creator id recorded |
| Same track twice | 409 |
| Unknown track value / unknown student | 400 / 404 |
| Quran teacher (no claim) | 403 |
| Foundation teacher (has access claim, not admin) read and write | 403 |
| A student enrolling themselves | 403 |
| No token | 401 |
| `MyTracks` as Foundation / Quran / both-tracks student | 200 with their own tracks only |
| `MyTracks` as a teacher | 403 |

## Browser
- Admin: registration form shows the two track cards (screen 2); student page shows the track card; "Add the other track" opens the confirmation modal and the card then shows both tracks (screen 3).
- Foundation student: sees the education item and lands on `/education/learn`.
- Quran-only student: no sidebar item; typing `/education` shows the no-access card.

## Bugs found by live testing and fixed on the branch
1. `MyTracks` returned 401 for students and the creator id was empty: the app's tokens carry the user id in the `UserId` claim, not `NameIdentifier`. Fixed; unit tests now use the real claim.
2. The landing page called the staff endpoint for students (harmless 403 in the console). Fixed.

## Note for the production deploy
`LearnEducationClaim` is a new default permission for the Student and Parent roles, so startup adds one claim row per student and parent. No existing row is changed.
