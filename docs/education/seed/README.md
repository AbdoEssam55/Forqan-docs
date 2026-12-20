# Education test data (fake, local only)

Test data for the Education section. The SQL starter and the full set are LOCAL only. The curriculum alone may also be loaded onto the live site on purpose (see "Loading the curriculum onto the live site").

| File | What it does |
|------|--------------|
| `stage4-local-test-seed.sql` | The Stage 4 starter: one fake level with three published lessons, assigned to the two TEST foundation students. |
| `stage5-local-test-seed.py` | The full Stage 5 set, built through the real API (see below). Safe to run again: it only adds what is missing. |
| `assets/` | Three tiny stand-in files (a letter picture, an exercise picture, a short test tone) used for the picture and audio cards. Moataz's real material replaces them. |

## Running the full set
1. Start the local API (see the private notes for the local run settings) and keep the local `Education` flag on.
2. Give the passwords through environment variables, so they are never written in a file:

   ```
   EDU_SEED_ADMIN_USER / EDU_SEED_ADMIN_PASSWORD         a local tenant admin
   EDU_SEED_TEACHER_USER / EDU_SEED_TEACHER_PASSWORD     the local TEST foundation teacher (optional)
   EDU_SEED_STUDENT_PASSWORD                             the password the new fake students get
   ```
3. `python docs/education/seed/stage5-local-test-seed.py` (add `--backdate` once, to age some activity so the teacher dashboard shows students who need follow-up; this edits the local database through `sqlcmd`).

The script refuses to run unless the API address is `localhost`.

## What it creates
- **Curriculum (all titles start with "TEST"):** a live letters level (8 lessons: letter, vowel mark, syllable and word lessons; text, picture and audio cards; 2 to 5 options; cards-only and exercises-only lessons; one reviewed-but-unpublished and one unreviewed draft), a live sentences and reading level (5 lessons including a six-option exercise and a lesson with no cards and no exercises), a draft level, and an empty level.
- **Students:** eight fake students `TEST آية` to `TEST عمر` (user names `testkid01` to `testkid08`), on the Foundation track; the first five belong to the TEST foundation teacher.
- **Assignments:** a whole level, two levels for some, a single lesson, a start date ten days ahead, one assignment cancelled (kept in the history), one made by the teacher herself.
- **Activity:** finished lessons with different scores (100, 75, 25, 0 and more), one lesson opened but not finished, some students untouched, and (with `--backdate`) two students whose last activity is about eleven days old.
- Every alert that real use produces (assignment alerts to students and parents) is produced too, because it all goes through the real API.

Existing TEST accounts (admin, foundation teacher, Quran teacher, students, parents) are used as they are; their passwords are in the private notes, not here.

## Loading the curriculum onto the live site (curriculum only)
The Education section is hidden in production (the `Education` flag plus the admin-only claim), so test content there can be tried freely by the few admins who see the section. Only the **curriculum** is loaded: levels, lessons, cards, pictures, audio and exercises, all titled "TEST ...". No students, logins, assignments or activity are created, so nothing appears anywhere else in the app (the shared student lists, leaderboard, fee and attendance screens are untouched).

```
EDU_SEED_API=https://api.alforqan.vip  EDU_SEED_ADMIN_USER=...  EDU_SEED_ADMIN_PASSWORD=...
python docs/education/seed/stage5-local-test-seed.py --curriculum-only --yes-this-is-production --dry-run   # shows what it would add, writes nothing
python docs/education/seed/stage5-local-test-seed.py --curriculum-only --yes-this-is-production             # does it
```
- The login must be an admin who holds the Education access claim.
- Both flags are required together, the address must be `https`, and `--backdate` is refused.
- It is safe to repeat: a second run adds nothing and uploads no more files (checked).
- It adds 4 levels and 14 lessons and uploads 3 tiny files (about 13 KB) to the media folder.
- **To remove it:** open the Curricula page and delete the four levels whose names start with "TEST بيانات:" (the trash button; nobody is assigned, so they delete cleanly, with their lessons, cards and exercises). The three small files stay on the server's media disk, which is harmless.
- To try the student side on the live site you register your own TEST student (the normal registration screen with the Foundation track) and assign something to them; the script deliberately does not create people.
