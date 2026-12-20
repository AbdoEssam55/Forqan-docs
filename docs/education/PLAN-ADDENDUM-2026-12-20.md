# Addendum to the Al-Furqan education plan (20 Dec 2026)

This amends `Al-Furqan Education Section: Staged Execution Plan`. It does not replace it. Nothing below is built until Abdo says go, except the course layer (EDU-067) and the removal of the test content from the live site, which Abdo asked for on 20 Dec.

## What the owner described
- Teaching stays on Google Meet or Zoom, with the teacher sharing her screen.
- One curriculum goes to everyone. The curriculum to add is Nour Al-Bayan.
- The platform adds the interactive layer: whiteboard, games and contests that students join from their phones.
- Progress is kept for each student.
- The memorization (hifz) side is fine as it is and stays untouched.
- Abdo's decision on 20 Dec: **live sessions only for now. No recorded lectures.**

## A finding about the competitor
Aya Kids' own page (ayakids.com/ar, read 20 Dec) says each child has a separate profile with detailed reports on letters and memorised verses. So "they have no per-student progress" does not hold. Our edge has to be deeper: mastery for each letter and haraka, live contest results counted in progress, and a list of who needs help. That is EDU-071 below.

Aya Kids also shows: Nour Al-Bayan as a staged curriculum, lessons "open to show in class", homework games, stars, badges, certificates for finishing a stage, a 7-day free trial and a price of 85 EGP a month. It does not show contests, a class calendar or replays.

## The eight points, adjusted to what is already built
| # | Point | Adjustment |
|---|---|---|
| 1 | No video or screen sharing | Accepted. Recorded to `DECISIONS.md` as a scope exclusion, together with the deferral of recorded lectures. |
| 2 | EDU-010 lesson types | EDU-010 is built and live. The enum is Letter, VowelMark, Syllable, Word, Sentence, Reading, Writing. New task **EDU-010b**: after Moataz confirms level one, add the curriculum's own units (letter forms, harakat, madd, sukoon, tanween, shadda if confirmed, words, sentences, Quranic text) and hide Syllable in the editor. The column is a byte, so no migration and no stored row breaks. |
| 3 | Level one as data | New task **EDU-009c** (half a day): `CURRICULUM-LEVEL-1.md` with the level, ordered lessons, each lesson's items and audio file names, from Moataz. Structure only, no book text, until point 7 is cleared. Done before any real content is entered. |
| 4 | Content-agnostic game engine | **EDU-030** accepts any ordered list of items. New tasks **EDU-064** letter recognition, **EDU-065** harakat reading, **EDU-066** word building. Q7 becomes a requirement. |
| 5 | Stage 7 order | 040, 041, 042, 043, 063, then **047 and 048 (contests)**, then 044, 045, 046, 049, 050. EDU-047 needs EDU-030 from Stage 6. |
| 6 | Assignment and progress first | EDU-018 and EDU-020 are already built and live. Met. Deepened by EDU-071. |
| 7 | Content rights gate | New **Q11**. No Nour Al-Bayan text, images or audio enters the database until Abdo confirms the institute has permission or buys the material. Only the name "منهج نور البيان" goes in. |
| 8 | Hifz untouched | Restated in `DECISIONS.md`. |

## New Stage 5b: course and live class (live sessions only)
| Task | What |
|---|---|
| EDU-067 | **Course layer.** A course (for example "منهج نور البيان") above levels, with title, description, cover picture, order and publish state. Student and parent pages show course cards with a progress bar. Built first. |
| EDU-068 | **Class schedule.** Weekly class times per course and group, with a pasted Meet or Zoom link. Students and parents see a "Next class" card with "Join class" and "Join activities". Reminders use the existing in-platform notifications. No video is built. |
| EDU-069 | **Presentation mode.** A full-screen, large-type view of a lesson's cards for the teacher to share on Meet, with next and back keys. |
| EDU-070 | **Attendance.** Recorded when a student joins the phone room, correctable by the teacher, shown in the progress report. |
| EDU-071 | **Per-item mastery.** Each letter or haraka is weak, learning or mastered, from exercises, games and contests. A teacher "needs help" list and a weekly parent summary. |
| EDU-072 | **Stage certificates.** Arabic, printable, through the existing report export. |

Quality bar for every new screen: mobile first and usable at 360px; loading skeletons and real empty states; pages open in under 1 second on 4G; Arabic only, with no English inside Arabic sentences; checked against the prototype before merge.

## Stage alignment
| Stage | Updated scope | State | Change |
|---|---|---|---|
| 0 | Decisions, flag, prototype, plus Q11 | Done. Q11 open | Add Q11. |
| 1 | Foundation, access, matrix | Done, live | None. |
| 2 | Tracks (one, the other or both) | Done, live | None. |
| 3 | Teacher dashboard | Done, live | None. |
| 4 | Student learning (EDU-010 to 019) | Done, live | EDU-010b waits for Moataz. |
| 5 | Editor, assignments, reports | Done, live | Meets point 6. Test content removed. |
| 5b | Course layer and live class (EDU-067 to 072) | EDU-067 in progress | New. |
| 6 | Games on the content-agnostic engine, plus EDU-064 to 066 | Not started | Reworked. |
| 7 | Live room, contests before the collaborative whiteboard | Not started | Reordered. |
| 8 | Stabilization | Not started | Unchanged. |

## Diff to the plan
- **Added:** EDU-009c, EDU-010b, EDU-064, 065, 066, 067, 068, 069, 070, 071, 072, Q11, Stage 5b.
- **Changed:** EDU-030 (any ordered list), Q7 (requirement).
- **Moved:** EDU-047 and 048 ahead of EDU-044 in Stage 7.
- **Already done:** points 6 (EDU-018, EDU-020) and the Stage 4 and 5 work that points 2 and 3 were written against.
- **Excluded:** video, screen sharing, recorded lectures.

## Answers needed from Abdo
1. **Q11:** has the institute permission to use Nour Al-Bayan, or will it buy the material for its students?
2. Moataz's level one, as structured data, and confirmation of the lesson units (is shadda part of it?).
3. Class schedule shape: fixed weekly times, or arranged class by class?
4. Q5 hosting capacity, Q6 expected number of foundation students, Q2 fees (still open from before).
5. Approval of the `AddEducationCourses` migration before it is merged to main.
