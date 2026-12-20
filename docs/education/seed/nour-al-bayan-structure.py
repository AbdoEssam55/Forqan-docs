"""Loads the STRUCTURE of the Nour Al-Bayan course: levels, lessons and one plain text card per lesson (the letter or mark itself).
No book text, pictures or audio: those come from Moataz's level one. Everything is a draft (unreviewed, unpublished).
Safe to repeat: existing levels and lessons (by title) are skipped.

  EDU_API=https://api.alforqan.vip  EDU_USER=...  EDU_PASS=...   python nour-al-bayan-structure.py [--dry-run]

Sources for the level order (public, not the book): the app store listing of Nour Al-Bayan (7 levels: letters, vowel marks,
elongation, sukun, tanween, emphasis, recitation rules) and the stage list shown on a public learning site
(letters, fatha, kasra, damma, madd, sukun, tanween, shaddah, connected reading). To be confirmed against Moataz's level one.
"""
import json, os, sys, time, urllib.request, urllib.error
API = os.environ.get("EDU_API", "https://api.alforqan.vip") + "/API/V01"
DRY = "--dry-run" in sys.argv
COURSE = "منهج نور البيان"
FATHA, KASRA, DAMMA, SUKUN, SHADDA = "\u064e", "\u0650", "\u064f", "\u0652", "\u0651"
TAN_F, TAN_K, TAN_D = "\u064b", "\u064d", "\u064c"
LETTERS = [("أ","ألف"),("ب","باء"),("ت","تاء"),("ث","ثاء"),("ج","جيم"),("ح","حاء"),("خ","خاء"),("د","دال"),("ذ","ذال"),("ر","راء"),
           ("ز","زاي"),("س","سين"),("ش","شين"),("ص","صاد"),("ض","ضاد"),("ط","طاء"),("ظ","ظاء"),("ع","عين"),("غ","غين"),("ف","فاء"),
           ("ق","قاف"),("ك","كاف"),("ل","لام"),("م","ميم"),("ن","نون"),("ه","هاء"),("و","واو"),("ي","ياء")]
SAMPLE = [("ب","باء"),("ت","تاء"),("ث","ثاء"),("ن","نون")]
SOLAR = "ت ث د ذ ر ز س ش ص ض ط ظ ل ن"
LUNAR = "أ ب ج ح خ ع غ ف ق ك م ه و ي"

def call(m, p, tok=None, body=None):
    req = urllib.request.Request(API + p, method=m, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "X-Tenant-Code": "alforqan"})
    if tok: req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode(); return r.status, (json.loads(t) if t else {})
    except urllib.error.HTTPError as e:
        t = e.read().decode()
        try: return e.code, json.loads(t)
        except Exception: return e.code, {}

def lessons_for(level):
    """(title, type, intro, [(card text, caption)])"""
    if level == "الحروف الهجائية":
        return [(f"حرف {n} ({l})", "Letter", f"تعرّف على حرف {n} وشكله.", [(l, n)]) for l, n in LETTERS]
    for name, mark, label in (("الفتحة", FATHA, "بالفتحة"), ("الكسرة", KASRA, "بالكسرة"), ("الضمة", DAMMA, "بالضمة")):
        if level == name:
            return [(f"{n} {label} ({l}{mark})", "VowelMark", f"اقرأ حرف {n} {label}.", [(l + mark, f"{n} {label}")]) for l, n in LETTERS]
    if level == "المدود":
        return [("المد بالألف", "VowelMark", "الفتحة قبل الألف تُمَدّ.", [(f"{l}{FATHA}ا" , f"{n} + مد الألف") for l, n in SAMPLE]),
                ("المد بالياء", "VowelMark", "الكسرة قبل الياء تُمَدّ.", [(f"{l}{KASRA}ي", f"{n} + مد الياء") for l, n in SAMPLE]),
                ("المد بالواو", "VowelMark", "الضمة قبل الواو تُمَدّ.", [(f"{l}{DAMMA}و", f"{n} + مد الواو") for l, n in SAMPLE])]
    if level == "السكون":
        return [("الحروف الساكنة", "VowelMark", "الحرف الساكن يُنطق بلا حركة.", [(f"أ{FATHA}{l}{SUKUN}", f"{n} ساكنة") for l, n in SAMPLE]),
                ("اللام الشمسية واللام القمرية", "VowelMark", "بعض الحروف شمسية وبعضها قمرية.", [(SOLAR, "الحروف الشمسية"), (LUNAR, "الحروف القمرية")])]
    if level == "التنوين":
        return [("تنوين الفتح", "VowelMark", "اقرأ الحرف بتنوين الفتح.", [(f"{l}{TAN_F}", n) for l, n in SAMPLE]),
                ("تنوين الكسر", "VowelMark", "اقرأ الحرف بتنوين الكسر.", [(f"{l}{TAN_K}", n) for l, n in SAMPLE]),
                ("تنوين الضم", "VowelMark", "اقرأ الحرف بتنوين الضم.", [(f"{l}{TAN_D}", n) for l, n in SAMPLE])]
    if level == "الشدة":
        return [("الشدة", "VowelMark", "الحرف المشدد يُنطق حرفين.", [(f"{l}{SHADDA}", n) for l, n in SAMPLE]),
                ("الشدة مع الفتحة", "VowelMark", "الشدة والفتحة معاً.", [(f"{l}{SHADDA}{FATHA}", n) for l, n in SAMPLE]),
                ("الشدة مع الكسرة", "VowelMark", "الشدة والكسرة معاً.", [(f"{l}{SHADDA}{KASRA}", n) for l, n in SAMPLE]),
                ("الشدة مع الضمة", "VowelMark", "الشدة والضمة معاً.", [(f"{l}{SHADDA}{DAMMA}", n) for l, n in SAMPLE]),
                ("الشدة مع التنوين", "VowelMark", "الشدة والتنوين معاً.", [(f"{l}{SHADDA}{TAN_F}", n) for l, n in SAMPLE])]
    return []   # التفخيم، أحكام التلاوة، القراءة المتصلة: left for Moataz's level one

LEVELS = ["الحروف الهجائية", "الفتحة", "الكسرة", "الضمة", "المدود", "السكون", "التنوين", "الشدة", "التفخيم", "أحكام التلاوة", "القراءة المتصلة"]
OLD_PLACEHOLDERS = {"الحروف وأشكالها", "الحركات", "المدود", "السكون", "التنوين", "الشدّة"}   # the first empty placeholders

def main():
    for _ in range(6):
        s, d = call("POST", "/Authentication/Login", body={"usernameOrEmail": os.environ["EDU_USER"], "password": os.environ["EDU_PASS"]})
        if s != 429: break
        time.sleep(15)
    if s != 200: sys.exit(f"login failed ({s})")
    tok = d["data"]["accessToken"]
    d = call("GET", "/Education/Content/Tree", tok)[1]["data"]
    course = next((c for c in d["courses"] if c["title"] == COURSE), None)
    if not course: sys.exit("course not found")
    levels = {l["title"]: l for l in d["levels"] if l.get("courseId") == course["id"]}
    for t in sorted(OLD_PLACEHOLDERS & levels.keys()):          # only EMPTY placeholders are removed
        l = levels[t]
        if not l["lessons"] and t not in LEVELS:
            print("remove placeholder", t, "(dry)" if DRY else call("DELETE", f"/Education/Content/Levels/{l['id']}", tok)[0]); del levels[t]
    made_l = made_x = 0
    for title in LEVELS:
        lv = levels.get(title)
        if not lv:
            if DRY: print("would add level", title); lv = {"id": "dry", "lessons": []}
            else:
                s, r = call("POST", "/Education/Content/Levels", tok, {"title": title, "courseId": course["id"]}); assert s == 200, (title, s)
                lv = {"id": r["data"]["id"], "lessons": []}
            made_l += 1
        have = {x["title"] for x in lv["lessons"]}
        for t, ty, intro, cards in lessons_for(title):
            if t in have: continue
            made_x += 1
            if DRY: continue
            s, r = call("POST", f"/Education/Content/Levels/{lv['id']}/Lessons", tok, {"title": t, "type": ty, "text": intro}); assert s == 200, (t, s, r)
            for text, cap in cards:
                s, _ = call("POST", f"/Education/Content/Lessons/{r['data']['id']}/Cards", tok, {"kind": "Text", "text": text, "mediaUrl": None, "caption": cap}); assert s == 200, (t, s)
    print(f"levels added {made_l}, lessons added {made_x}", "(dry run, nothing written)" if DRY else "")

main()
