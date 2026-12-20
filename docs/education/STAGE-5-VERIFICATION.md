# Stage 5: content editor, assignment, report: verification notes

Fake TEST accounts only, local databases only (`Alf_Edu_Dev_App`).

## EDU-011: curriculum tree (2026-12-20)

### API, real tokens (21 checks, all passed)
| Case | Result |
|------|--------|
| Admin reads the tree | 200, drafts included (the seeded unpublished lesson shows) |
| Create level / lesson | new items start as drafts; titles trimmed; blank title 400; lesson in a missing level 404 |
| Reorder lessons / levels | persisted; a partial or foreign id list is rejected (400) |
| Rename level | saved |
| Delete an assigned or used level | 409, nothing removed |
| Delete an unused lesson / level | 200, its cards and exercises go with it |
| Foundation teacher (holds the access claim), Quran teacher, student, parent | 403 on tree, create, delete and reorder |
| No token | 401 |
| Student curriculum afterwards | still loads (no regression) |

### Browser (as the TEST admin)
- The Curricula page shows both levels, draft and published badges, card and exercise counts. Screenshot: `screenshots/edu-011-editor.png`.
- Arrow buttons move a lesson at once and show "order saved"; the order was restored afterwards.
- Add level through the form; delete an unused level (confirmation dialog first); delete of the assigned seeded level is refused with the Arabic "students already used this" message and the level stays.
- Drag and drop uses the browser's native events; it was not exercised by the automated browser, only the arrows were (see open item).

### Bug found by live testing, fixed on the spot
A foundation teacher who typed the Curricula address saw the editor's title and "add level" box above a load-failed message. The server had refused the data, but the controls should not show. The page now shows only "editing curricula is for the admin only" for non-admins.

### Tests
Backend: 680 pass, 1 old failure (`HifzProgressHelperTests`, failing before this work). Frontend: 87 unit tests pass; type-check clean.

### Open item
Native drag and drop needs one manual try in a real browser by Abdo (the arrows cover the same function and are keyboard accessible).
