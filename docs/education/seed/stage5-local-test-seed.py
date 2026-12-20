#!/usr/bin/env python3
"""
Education section: rich FAKE test data for the local environment (Stage 5).

Builds, through the real API (so every rule and alert behaves exactly as for real users):
  * a varied curriculum: published / draft / empty levels; lessons of every type; cards of every kind;
    exercises with 2 to 6 options, with and without pictures; reviewed / unreviewed; published / draft;
    lessons with only cards, only exercises, and neither
  * 8 extra fake students (TEST ...), enrolled on the Foundation track, some with the TEST foundation teacher
  * assignments: a whole level, a single lesson, a future start date, a cancelled one
  * student activity: finished lessons with different scores, one in progress, one untouched
  * (optional, --backdate) older activity, so the teacher dashboard shows "needs follow-up" students

LOCAL by default. It refuses to run unless the API is on localhost, and --backdate only edits the local database.
The ONE exception is a deliberate, curriculum-only load onto the live site (the Education section is hidden there, and only
admins holding the Education claim see it): it needs  --curriculum-only --yes-this-is-production  together, creates no students,
no logins and no assignments, and --dry-run shows what it would add without writing anything.
It is safe to run again: everything is matched by its TEST title / user name and skipped when it exists.
Credentials are NOT stored here; give them through environment variables:

  EDU_SEED_ADMIN_USER, EDU_SEED_ADMIN_PASSWORD      a local tenant admin
  EDU_SEED_TEACHER_USER, EDU_SEED_TEACHER_PASSWORD  the local TEST foundation teacher (optional; enables a teacher-made assignment)
  EDU_SEED_STUDENT_PASSWORD                         the password given to the new fake students
Optional: EDU_SEED_PREFIX (level-title prefix, default "TEST بيانات"; must contain TEST), EDU_SEED_API (default http://localhost:5145), EDU_SEED_TENANT (default alforqan),
          EDU_SEED_DB (default Alf_Edu_Dev_App, used only by --backdate through sqlcmd on the local server ".")

Usage:  python stage5-local-test-seed.py [--backdate]                                   (local: everything)
        python stage5-local-test-seed.py --curriculum-only [--dry-run]                      (local: curriculum only)
        EDU_SEED_API=https://api.alforqan.vip python stage5-local-test-seed.py \
            --curriculum-only --yes-this-is-production [--dry-run]                          (live: curriculum only)
"""
import json, os, subprocess, sys, urllib.error, urllib.parse, urllib.request, uuid
from datetime import datetime, timedelta, timezone

BASE = os.environ.get("EDU_SEED_API", "http://localhost:5145").rstrip("/")
TENANT = os.environ.get("EDU_SEED_TENANT", "alforqan")
DB = os.environ.get("EDU_SEED_DB", "Alf_Edu_Dev_App")
PREFIX = os.environ.get("EDU_SEED_PREFIX", "TEST بيانات")   # every level title starts with this (it must contain TEST)
if "TEST" not in PREFIX:
    sys.exit("EDU_SEED_PREFIX must contain the word TEST, so seeded content is always recognisable.")
API = BASE + "/API/V01"
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

ARGS = set(sys.argv[1:])
DRY_RUN = "--dry-run" in ARGS
CURRICULUM_ONLY = "--curriculum-only" in ARGS
host = urllib.parse.urlparse(BASE).hostname
IS_LOCAL = host in ("localhost", "127.0.0.1", "::1")
if not IS_LOCAL:
    # The live site: only the curriculum, only on purpose. Nothing below this point has touched the network yet.
    if not (CURRICULUM_ONLY and "--yes-this-is-production" in ARGS):
        sys.exit(f"Refusing to run: {BASE} is not a local server.\n"
                 "Loading onto the live site is allowed only as  --curriculum-only --yes-this-is-production  (no students, no logins, no assignments).")
    if "--backdate" in ARGS:
        sys.exit("--backdate edits a local database and cannot be used with a live site.")
    if not BASE.startswith("https://"):
        sys.exit("The live site must be reached over https.")

def env(name, required=True):
    v = os.environ.get(name)
    if required and not v:
        sys.exit(f"Missing environment variable {name} (see the top of this file).")
    return v

DRY_COUNT = {"writes_skipped": 0}

def call(method, path, token=None, body=None, raw=None, ctype="application/json"):
    if DRY_RUN and method != "GET" and not path.startswith("/Authentication/"):
        DRY_COUNT["writes_skipped"] += 1                       # nothing is written in a dry run: pretend it worked
        return 200, {"data": {"id": "dry-" + uuid.uuid4().hex[:8], "url": "/education/images/dry-run.png", "created": 0, "skipped": 0, "items": []}}
    data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
    req = urllib.request.Request(API + path, method=method, data=data, headers={"Content-Type": ctype, "X-Tenant-Code": TENANT})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            t = r.read().decode()
            return r.status, (json.loads(t) if t else {})
    except urllib.error.HTTPError as e:
        t = e.read().decode()
        try:
            return e.code, json.loads(t)
        except Exception:
            return e.code, {}

def login(user, password):
    import time
    for attempt in range(6):                                  # the API limits quick repeated logins (HTTP 429): wait and try again
        s, d = call("POST", "/Authentication/Login", body={"usernameOrEmail": user, "password": password})
        if s != 429:
            break
        time.sleep(15)
    if s != 200:
        sys.exit(f"Login failed for {user} (HTTP {s}). Is the local API running and are the credentials right?")
    return d["data"]["accessToken"]

def multipart(fields, files=()):
    bd = "----seed" + uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for name, filename, content, mime in files:
        parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{name}"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + content + b"\r\n")
    parts.append(f"--{bd}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={bd}"

def sql(query):
    r = subprocess.run(["sqlcmd", "-S", ".", "-E", "-C", "-d", DB, "-h", "-1", "-W", "-f", "65001", "-Q", "SET NOCOUNT ON; " + query],
                       capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()

def say(message):
    if DRY_RUN:
        print("  would add ->", message)

C = "/Education/Content"
stats = {"levels": 0, "lessons": 0, "students": 0, "assignments": 0, "lessons_played": 0}

# ------------------------------------------------------------------ content

TEXT, IMAGE, AUDIO = 1, 2, 3
LETTER, VOWEL, SYLLABLE, WORD, SENTENCE, READING, WRITING = 1, 2, 3, 4, 5, 6, 7

def media(admin):
    """Upload the three small stand-in files once and return their stored URLs."""
    urls = {}
    for key, kind, fname, mime in (("img1", "image", "sample_baa.png", "image/png"), ("img2", "image", "sample_q.png", "image/png"), ("aud", "audio", "sample_tone.wav", "audio/wav")):
        with open(os.path.join(ASSETS, fname), "rb") as f:
            body, ct = multipart({}, [("file", fname, f.read(), mime)])
        s, d = call("POST", f"{C}/Media/{kind}", admin, raw=body, ctype=ct)
        if s != 200:
            sys.exit(f"Upload of {fname} failed (HTTP {s}).")
        urls[key] = d["data"]["url"]
    return urls

def ex(q, options, correct, image=None):
    return {"question": q, "options": options, "correct": correct, "image": image}

def build_content(admin, m):
    s, d = call("GET", C + "/Tree", admin)
    levels = {l["title"]: l for l in d["data"]["levels"]}
    correct = {}   # exercise id -> correct index, filled for lessons we create (used when students play)
    lesson_ids = {}

    def level(title, description, publish):
        if title in levels:
            return levels[title]["id"], {x["title"] for x in levels[title]["lessons"]}
        s, d = call("POST", C + "/Levels", admin, {"title": title, "description": description})
        stats["levels"] += 1
        say(f"level  : {title}")
        return d["data"]["id"], set()

    def lesson(level_id, existing, title, ltype, intro, cards, exercises, reviewed, publish):
        if title in existing:
            return
        s, d = call("POST", f"{C}/Levels/{level_id}/Lessons", admin, {"title": title, "type": ltype, "text": intro})
        lid = d["data"]["id"]; stats["lessons"] += 1; lesson_ids[title] = lid
        say(f"lesson : {title}  ({len(cards)} cards, {len(exercises)} exercises, {'published' if publish else 'draft'})")
        for kind, text, url, caption in cards:
            call("POST", f"{C}/Lessons/{lid}/Cards", admin, {"kind": kind, "text": text, "mediaUrl": url, "caption": caption})
        for e in exercises:
            s, r = call("POST", f"{C}/Lessons/{lid}/Exercises", admin, {"question": e["question"], "imageUrl": e["image"], "options": e["options"], "correctIndex": e["correct"]})
            correct[r["data"]["id"]] = e["correct"]
        if reviewed:
            call("PUT", f"{C}/Lessons/{lid}/Review", admin, {"reviewed": True})
        if publish:
            s, _ = call("POST", f"{C}/Lessons/{lid}/Publish", admin)
            if s != 200:
                print(f"  note: could not publish '{title}' (HTTP {s})")

    def E(question, options, correct_index, image=None):
        return {"question": question, "options": options, "correct": correct_index, "image": image}

    # ---- level A: letters (published), every lesson type with cards and exercises
    a, ex_a = level(f"{PREFIX}: الحروف الهجائية", "مستوى تجريبي: حروف وحركات ومقاطع وكلمات", True)
    lesson(a, ex_a, "TEST حرف الألف", LETTER, "نتعلّم حرف الألف.", [(TEXT, "أ", None, "أَرْنَب"), (IMAGE, None, m["img1"], "شكل الحرف"), (AUDIO, None, m["aud"], "صوت تجريبي")],
           [E("أي كلمة تبدأ بحرف الألف؟", ["أرنب", "بطة"], 0), E("ما هذا الحرف؟", ["أ", "ب", "ت"], 0, m["img2"])], True, True)
    lesson(a, ex_a, "TEST حرف الباء", LETTER, "نتعلّم حرف الباء.", [(TEXT, "ب", None, "بَطَّة"), (IMAGE, None, m["img1"], None)],
           [E("كم نقطة تحت الباء؟", ["واحدة", "اثنتان", "ثلاث", "لا توجد"], 0)], True, True)
    lesson(a, ex_a, "TEST حرف التاء", LETTER, None, [(TEXT, "ت", None, "تُفَّاحَة")],
           [E("أي حرف هذا؟", ["ت", "ث", "ب", "ن", "ي"], 0), E("كم نقطة فوق التاء؟", ["واحدة", "اثنتان"], 1)], True, True)
    lesson(a, ex_a, "TEST الفتحة", VOWEL, "الفتحة فوق الحرف.", [(TEXT, "بَ", None, "باء مفتوحة"), (AUDIO, None, m["aud"], "الفتحة")],
           [E("أين تُكتب الفتحة؟", ["فوق الحرف", "تحت الحرف"], 0)], True, True)
    lesson(a, ex_a, "TEST مقطع: با", SYLLABLE, "نقرأ المقطع.", [(TEXT, "با", None, "باء + ألف"), (IMAGE, None, m["img2"], None)], [], True, True)   # cards only
    lesson(a, ex_a, "TEST كلمة: بابا", WORD, None, [], [E("كم حرفاً في كلمة بابا؟", ["٢", "٣", "٤"], 2), E("ما أول حرف في بابا؟", ["ب", "ا"], 0)], True, True)   # exercises only
    lesson(a, ex_a, "TEST درس مراجَع ولم يُنشر", LETTER, "جاهز للنشر.", [(TEXT, "ث", None, None)], [E("ما هذا؟", ["ث", "ت"], 0)], True, False)   # reviewed, not published
    lesson(a, ex_a, "TEST درس مسودة بلا مراجعة", LETTER, None, [(TEXT, "ج", None, None)], [], False, False)

    # ---- level B: sentences and reading (published, mixed states)
    b, ex_b = level(f"{PREFIX}: الجمل والقراءة", "مستوى تجريبي: جمل وقراءة وكتابة", True)
    lesson(b, ex_b, "TEST جملة: هذا بيت", SENTENCE, "نقرأ جملة قصيرة.", [(TEXT, "هذا بَيْتٌ", None, "جملة")],
           [E("ماذا نقرأ؟", ["هذا بيت", "هذه بطة"], 0, m["img1"])], True, True)
    lesson(b, ex_b, "TEST جملة: بابا في البيت", SENTENCE, None, [(TEXT, "بابا في البيت", None, None), (AUDIO, None, m["aud"], None)],
           [E("أين بابا؟", ["في البيت", "في المدرسة", "في السوق"], 0)], True, True)
    lesson(b, ex_b, "TEST قراءة: نص قصير", READING, "اقرأ النص بصوت واضح. " * 8, [(TEXT, "ذهبت سلمى إلى المدرسة.", None, "نص للقراءة")],
           [E("إلى أين ذهبت سلمى؟", ["المدرسة", "السوق", "الحديقة", "البيت", "المسجد", "المكتبة"], 0)], True, True)   # six options
    lesson(b, ex_b, "TEST كتابة: حرف الباء", WRITING, "نكتب حرف الباء على السطر.", [(IMAGE, None, m["img1"], "كيف نكتب الباء")], [], True, True)
    lesson(b, ex_b, "TEST درس فارغ", WORD, "درس بلا بطاقات ولا تمارين (مسودة).", [], [], False, False)

    # ---- level C: a whole draft level, level D: empty
    c, ex_c = level(f"{PREFIX}: مستوى مسودة", "لم يُنشر بعد", False)
    lesson(c, ex_c, "TEST درس في مستوى مسودة", LETTER, None, [(TEXT, "ح", None, None)], [E("ما هذا؟", ["ح", "خ"], 0)], True, False)
    level(f"{PREFIX}: مستوى فارغ", None, False)

    # remember every exercise answer (also for lessons that already existed), so students can play them
    s, d = call("GET", C + "/Tree", admin)
    for l in d["data"]["levels"]:
        for x in l["lessons"]:
            s, det = call("GET", f"{C}/Lessons/{x['id']}", admin)
            for e in det["data"]["exercises"]:
                correct[e["id"]] = e["correctIndex"]
            lesson_ids[x["title"]] = x["id"]
    s, d = call("GET", C + "/Tree", admin)
    final_levels = {l["title"]: l for l in d["data"]["levels"]}
    for t in (f"{PREFIX}: الحروف الهجائية", f"{PREFIX}: الجمل والقراءة"):
        if t in final_levels:
            call("POST", f"{C}/Levels/{final_levels[t]['id']}/Publish", admin)   # needs a live lesson; ignored if already live
    return final_levels, correct, lesson_ids

# ------------------------------------------------------------------ students

KIDS = [("آية", 2), ("بلال", 1), ("جنى", 2), ("حمزة", 1), ("دانة", 2), ("زياد", 1), ("سلمى", 2), ("عمر", 1)]

def find_student_id(admin, full_name):
    """An existing student by exact name through the normal students list (works for students not enrolled yet)."""
    s, d = call("GET", "/Students/List?pageNumber=1&pageSize=50&search=" + urllib.parse.quote(full_name), admin)
    for item in ((d.get("data") or {}).get("items") or (d.get("data") or {}).get("data") or []):
        if (item.get("fullName") or "") == full_name:
            return item["id"]
    return None

def build_students(admin, password):
    s, d = call("GET", "/Education/Reports/Students", admin)
    enrolled = {x["fullName"]: x["studentId"] for x in (d.get("data") or [])}
    kids = []
    for i, (name, gender) in enumerate(KIDS, start=1):
        username = f"testkid{i:02d}"
        full = f"TEST {name}"
        sid = enrolled.get(full)
        if sid is None:
            sid = find_student_id(admin, full)               # created on an earlier run, not enrolled yet
        if sid is None:
            body, ct = multipart({
                "Username": username, "Email": f"{username}@test.local", "Password": password, "ConfirmPassword": password,
                "FirstName": "TEST", "LastName": name, "Gender": str(gender), "ResidenceCountry": "SA", "CurrentJuzNumber": "30",
                "ReachedSurahId": "114", "ReachedAyahNumber": "1", "HifzDirection": "2", "DateOfBirth": "2018-05-01T00:00:00", "TimeZoneId": "Asia/Riyadh",
            })
            s, r = call("POST", "/Students/create-with-user", admin, raw=body, ctype=ct)
            if s not in (200, 201):                          # the API answers 201 Created
                print(f"  could not create {username} (HTTP {s}): {(r or {}).get('message')}")
                continue
            sid = r["data"]["id"]
            stats["students"] += 1
        if full not in enrolled:
            s, _ = call("POST", f"/Education/Students/{sid}/Enrollments", admin, {"track": "Foundation"})
            if s not in (200, 201):
                print(f"  could not enroll {full} (HTTP {s})")
                continue
        kids.append((full, username, sid))
    return kids

def set_teachers(admin, kids):
    s, d = call("GET", "/Education/Teachers", admin)
    teachers = d.get("data") or []
    if not teachers:
        print("  no foundation teacher found: students stay unassigned"); return None
    tid = teachers[0]["userId"]
    for n, (full, username, sid) in enumerate(kids):
        call("PUT", f"/Education/Students/{sid}/Teacher", admin, {"teacherUserId": tid if n < 5 else None})
    return tid

# ------------------------------------------------------------------ assignments and play

def assign(token, student_ids, level_id=None, lesson_id=None, start=None):
    s, d = call("POST", "/Education/Assignments", token, {"studentIds": student_ids, "levelId": level_id, "lessonId": lesson_id, "startDate": start})
    if s == 200:
        stats["assignments"] += d["data"]["created"]
    return s

def play(student_token, correct, accuracy, max_lessons):
    """Complete up to max_lessons of the student's current lessons; `accuracy` is the share of right answers (0-1) over everything they answer."""
    done = 0
    answered = 0
    for _ in range(max_lessons):
        s, d = call("GET", "/Education/Learn/Curriculum", student_token)
        cur = [x for l in d["data"]["levels"] for x in l["lessons"] if x["state"] == "Current"]
        if not cur:
            break
        s, d = call("GET", f"/Education/Learn/Lessons/{cur[0]['id']}", student_token)
        if s != 200:
            break
        for e in d["data"]["exercises"]:
            right = correct.get(e["id"], 0)
            wrong = (right + 1) % len(e["options"])
            # a running ratio: out of every answer so far, the right ones stay as close to `accuracy` as whole answers allow
            is_right = int((answered + 1) * accuracy + 1e-9) > int(answered * accuracy + 1e-9)
            call("POST", f"/Education/Learn/Exercises/{e['id']}/Answer", student_token, {"selectedIndex": right if is_right else wrong})
            answered += 1
        s, _ = call("POST", f"/Education/Learn/Lessons/{cur[0]['id']}/Complete", student_token, {})
        if s == 200:
            done += 1; stats["lessons_played"] += 1
    return done

def has_activity(admin, student_id):
    """True when the student already has a started or finished lesson (so a second run does not play on)."""
    s, d = call("GET", f"/Education/Reports/Students/{student_id}", admin)
    sm = (d.get("data") or {}).get("summary") or {}
    return (sm.get("completed", 0) + sm.get("inProgress", 0)) > 0

def open_only(student_token):
    """Open the first current lesson without finishing it (an 'in progress' lesson)."""
    s, d = call("GET", "/Education/Learn/Curriculum", student_token)
    cur = [x for l in d["data"]["levels"] for x in l["lessons"] if x["state"] == "Current"]
    if cur:
        call("GET", f"/Education/Learn/Lessons/{cur[0]['id']}", student_token)

def main():
    backdate = "--backdate" in sys.argv
    admin = login(env("EDU_SEED_ADMIN_USER"), env("EDU_SEED_ADMIN_PASSWORD"))
    pw = env("EDU_SEED_STUDENT_PASSWORD", required=not CURRICULUM_ONLY)
    print("Curriculum ..." + (" (dry run: nothing is written)" if DRY_RUN else ""))
    # upload the sample files only when something is missing, so a repeat run leaves no duplicate files behind
    s, tree = call("GET", C + "/Tree", admin)
    have = {l["title"]: len(l["lessons"]) for l in (tree.get("data") or {}).get("levels", [])}
    complete = (have.get(f"{PREFIX}: الحروف الهجائية", 0) >= 8 and have.get(f"{PREFIX}: الجمل والقراءة", 0) >= 5
                and f"{PREFIX}: مستوى مسودة" in have and f"{PREFIX}: مستوى فارغ" in have)
    m = {"img1": None, "img2": None, "aud": None} if complete else media(admin)
    levels, correct, lessons = build_content(admin, m)
    if CURRICULUM_ONLY:
        verb = "Would add" if DRY_RUN else "Added"
        print(f"\n{verb}: {stats['levels']} levels and {stats['lessons']} lessons (cards, pictures, audio and exercises included)."
              + (f" Writes skipped: {DRY_COUNT['writes_skipped']}." if DRY_RUN else ""))
        print("No students, logins, assignments or activity were created (curriculum only).")
        return
    A_check = levels.get(f"{PREFIX}: الحروف الهجائية")
    if A_check is None:
        sys.exit("The curriculum is not there yet (dry run?). Run without --dry-run first.")
    A = levels[f"{PREFIX}: الحروف الهجائية"]["id"]; B = levels[f"{PREFIX}: الجمل والقراءة"]["id"]
    print("Students ...")
    kids = build_students(admin, pw)
    teacher_id = set_teachers(admin, kids)
    ids = [sid for _, _, sid in kids]
    if len(ids) < 8:
        print(f"  only {len(ids)} of 8 students available; continuing with those")

    print("Assignments ...")
    when = (datetime.now(timezone.utc) + timedelta(days=10)).strftime("%Y-%m-%d")
    assign(admin, ids[0:6], level_id=A)                                   # kids 1-6: the letters level
    assign(admin, ids[0:3], level_id=B)                                   # kids 1-3: also sentences
    if len(ids) > 6:
        assign(admin, [ids[6]], lesson_id=lessons["TEST جملة: هذا بيت"])   # kid 7: one single lesson
    if len(ids) > 7:
        assign(admin, [ids[7]], level_id=A, start=when)                   # kid 8: starts in 10 days
    if len(ids) > 3:                                                      # a cancelled assignment stays in the history (made once)
        s, d = call("GET", "/Education/Assignments?studentId=" + ids[3], admin)
        if not any(a["levelId"] == B for a in d["data"]):
            assign(admin, [ids[3]], level_id=B)
            s, d = call("GET", "/Education/Assignments?studentId=" + ids[3], admin)
            for a in d["data"]:
                if a["levelId"] == B and a["status"] == "Active":
                    call("DELETE", f"/Education/Assignments/{a['id']}", admin)
    tu, tp = os.environ.get("EDU_SEED_TEACHER_USER"), os.environ.get("EDU_SEED_TEACHER_PASSWORD")
    if tu and tp and len(ids) > 4:                                        # one assignment made by the teacher herself
        assign(login(tu, tp), [ids[4]], level_id=B)

    print("Student activity ...")
    plan = {0: (1.0, 6), 1: (0.75, 4), 2: (0.5, 2), 3: (1.0, 1), 6: (0.6, 1)}   # kid index -> (accuracy, lessons)
    for idx, (acc, n) in plan.items():
        if idx < len(kids) and not has_activity(admin, kids[idx][2]):
            play(login(kids[idx][1], pw), correct, acc, n)
    if len(kids) > 4 and not has_activity(admin, kids[4][2]):
        open_only(login(kids[4][1], pw))                                  # kid 5: opened a lesson, did not finish

    if backdate and len(ids) > 5:
        print("Back-dating some activity (local database only) ...")
        old = lambda col: f"DATEADD(day, -11, {col})"
        for idx in (3, 4):
            sql(f"UPDATE EducationAttempts SET CreatedAt = {old('CreatedAt')} WHERE StudentId = '{ids[idx]}'; "
                f"UPDATE EducationProgress SET StartedAt = {old('StartedAt')}, CompletedAt = CASE WHEN CompletedAt IS NULL THEN NULL ELSE {old('CompletedAt')} END WHERE StudentId = '{ids[idx]}'")
        sql(f"UPDATE EducationEnrollments SET StartDate = DATEADD(day, -12, StartDate) WHERE StudentId = '{ids[5]}' AND Track = 2")   # kid 6: never active, started long ago

    print("\nDone. Added this run:", json.dumps(stats))
    print("New fake students:", ", ".join(f"{u} ({n})" for n, u, _ in kids))

if __name__ == "__main__":
    main()
