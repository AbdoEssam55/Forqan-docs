# Stage 0 and 1: live verification (2026-12-11)

Run locally against fresh local-only databases (`Alf_Edu_Dev_App`, `Alf_Edu_Dev_Host`). No shared or production data touched.

## API (real tokens)
| Case | Result |
|------|--------|
| Flag off, admin calls `GET /Education/Access` | 404 |
| No token | 401 |
| Flag on, admin | 200, landing `curricula` |
| Flag on, Quran teacher (no claim) | 403 |
| Flag on, Teacher + `AccessEducationClaim` | 200, landing `dashboard` |

## Browser
| Case | Result |
|------|--------|
| Admin | Sidebar shows "القسم التعليمي" with "جديد" and sub-items المناهج, الجلسات; `/education` redirects to `/education/curricula` |
| Quran teacher | No sidebar item; typing `/education` shows the no-permission card |
| Foundation teacher | Sidebar item with sub-items طلابي, الجلسات; lands on `/education/dashboard` |
| Flag switched off in host DB | Item disappears; the page shows "القسم التعليمي غير متاح" |

Admin users received the new claim automatically at startup (role-default top-up); teachers did not.

## How to repeat locally
1. Create an empty host database, set `ConnectionStrings__dbcontext` and `ConnectionStrings__HostDb`, run the API (it migrates and seeds; Admin / `Admin1234#`).
2. Create the flag: one row in `FeatureFlagDefinitions` (`Education`) and one in `TenantFeatureFlags` (`IsEnabled = 1`). The host feature-flags admin page does the same.
3. Give a teacher access by adding the Education claim to that teacher.
4. Run the frontend with `NEXT_PUBLIC_TENANT_API_BASE_URL` and `NEXT_PUBLIC_HOST_API_BASE_URL` pointing at the API.

## Tests
Backend 577 pass, 1 existing failure (`HifzProgressHelperTests`, fails on main before our changes). Frontend 47 pass.
