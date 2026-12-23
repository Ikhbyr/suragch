#!/usr/bin/env python
"""lessons/*.json файлуудаас вэб сайтын өгөгдөл, дууг бэлдэнэ.

Хэрэглээ:
    python build_site.py

Үр дүн: site/data/lessons.js, site/audio/*.mp3, site/videos/*.mp4
YouTube-д байршуулсны дараа JSON файлд "youtube_id" нэмбэл сайт YouTube-ээс тоглуулна.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import make_lesson as M  # noqa: E402

SITE = os.path.join(ROOT, "site")


def line_window(vals, mx):
    """Тоон хэрчмийн 11 цэгтэй цонх: 10 хүртэл бол 0-10, 20 хүртэл бол хэрэгтэй хэсэг (жишээ нь 9-19)."""
    lo = 0 if mx <= 10 else max(0, min(min(vals) - 1, mx - 10))
    return lo, [str(v) for v in range(lo, lo + 11)]


def math_data(cfg, R, N):
    """Математикийн хичээл: тооны карт, бодлого, тоглоомын тохиргоо."""
    from make_math import (NOM, ATTR, GEN, ORD, ORDT, expr_sentence, cmp_sign, parse_chain, chain_vals,
                           chain_toks, chain_sentence, parse_missing)
    nums, problems, maxn, kinds = [], [], 0, set()
    for sec in cfg["sections"]:
        for it in sec["items"]:
            ty = it["type"]
            if "?" in it.get("e", "") or ty in ("fill", "hopto"):   # нуугдсан тоо: "3 + ? = 5"
                if ty == "fill":
                    add = it.get("op", "+") == "+"
                    a, op, c, h = it["a"], "+" if add else "−", it["c"], 2
                    b = abs(c - a)
                elif ty == "hopto":
                    a, c, h = it["start"], it["end"], 2
                    op, b = "+" if c > a else "−", abs(c - a)
                else:
                    a, op, b, c, h = parse_missing(it["e"])
                kinds.add("missing")
                maxn = max(maxn, a, b, c)
                problems.append({"t": [str(a), op, str(b), "=", str(c)], "h": h, "emoji": "",   # утсанд нэг мөрөнд
                                 "a": N(expr_sentence(a, op, b, c))})
                continue
            if it.get("e") or ty == "jumps":   # гурван тоотой илэрхийлэл: тоглоом нь нэмэх/хасах холимог
                if ty == "jumps":
                    nm, op = [it["start"]] + [abs(k) for k in it["steps"]], ["+" if k > 0 else "−" for k in it["steps"]]
                else:
                    nm, op = parse_chain(it["e"])
                kinds.update("add" if o == "+" else "sub" for o in op)
                maxn = max(maxn, *chain_vals(nm, op), *nm)
                toks = chain_toks(nm, op) + ["=", str(chain_vals(nm, op)[-1])]
                problems.append({"t": toks, "h": len(toks) - 1, "emoji": "",   # урт илэрхийлэл: утсанд багтана
                                 "a": N(chain_sentence(nm, op))})
                continue
            if ty in ("ordinal", "which", "find", "sides"):   # дэс дугаар
                kinds.add("ordinal")
                row = it["row"]
                maxn = max(maxn, len(row))
                if ty == "ordinal" and not nums:
                    nums += [{"n": i + 1, "ord": True, "word": ORD[i + 1], "emoji": row[i], "row": row}
                             for i in range(len(row))]
                elif ty == "which":
                    n = it["target"] + 1
                    names = it.get("names")
                    ans = it.get("answer") or (f"{M.cap(names[n - 1])} {ORDT[n]} байна." if names else M.cap(ORD[n]) + ".")
                    problems.append({"row": row, "ring": n - 1, "t": [f"{n}-р"], "h": 0, "a": N(ans)})
                elif ty == "find":
                    n, k = it["n"], len(row)
                    i = k - n if it.get("from") == "right" else n - 1
                    problems.append({"row": row, "ring": i, "t": [f"{n}-р"], "h": 0, "right": it.get("from") == "right",
                                     "a": N(it.get("answer") or f"Энэ бол {ORD[n]}.")})
                elif ty == "sides":
                    i, k, names = it["target"], len(row), it["names"]
                    problems.append({"row": row, "ring": i, "t": ["зүүн", f"{i + 1}-р"], "h": 1,
                                     "a": N(f"{M.cap(names[i])} зүүн талаас {ORDT[i + 1]} байна.")})
                    problems.append({"row": row, "ring": i, "t": ["баруун", f"{k - i}-р"], "h": 1, "right": True,
                                     "a": N(f"{M.cap(names[i])} баруун талаас {ORDT[k - i]} байна.")})
                continue
            if ty in ("neighbors", "neighbor"):   # хөрш тоо
                kinds.add("neighbor")
                n, maxn = it["n"], max(maxn, 10)
                if ty == "neighbors":
                    nums.append({"n": n, "word": f"{NOM[n - 1]}, {NOM[n]}, {NOM[n + 1]}", "emoji": it["who"][1],
                                 "sa": N(f"{M.cap(GEN[n])} бага хөрш нь {NOM[n - 1]}."),
                                 "sa2": N(f"{M.cap(GEN[n])} их хөрш нь {NOM[n + 1]}.")})
                else:
                    for h in {"small": [0], "big": [2], "both": [0, 2], "mid": [1]}[it["side"]]:
                        problems.append({"t": [str(n - 1 + k) for k in range(3)], "h": h, "emoji": "🏠",
                                         "a": R(M.cap(NOM[n - 1 + h]) + ".")})
                continue
            if ty in ("line", "online", "jumpto", "jump"):   # тоон хэрчим
                if ty == "jump" and it.get("expr"):   # илэрхийлэл бодох: тоглоом нь нэмэх/хасах
                    kinds.add("add" if it["steps"] > 0 else "sub")
                else:
                    kinds.add("line")
                maxn = max(maxn, it.get("max", 10))
                if ty == "line" and not nums:
                    nums += [{"n": n, "word": NOM[n], "emoji": it.get("emoji", "🐸") if n else "", "sa": ""} for n in range(11)]
                elif ty in ("online", "jumpto"):
                    n = it["n"]
                    lo, t = line_window([n], it.get("max", 10))
                    problems.append({"line": True, "at": n - lo if ty == "online" else None, "t": t,
                                     "h": n - lo, "emoji": it["emoji"] if ty == "online" else "", "a": R(M.cap(NOM[n]) + ".")})
                elif ty == "jump":
                    st, k = it["start"], it["steps"]
                    ans = (N(expr_sentence(st, "+" if k > 0 else "−", abs(k), st + k)) if it.get("expr")
                           else R(M.cap(NOM[st + k]) + "."))
                    lo, t = line_window([st, st + k], it.get("max", 10))
                    problems.append({"line": True, "at": st - lo, "t": t, "h": st + k - lo,
                                     "jump": k, "emoji": it["emoji"], "a": ans})
                continue
            if ty in ("bond", "bondq"):   # тооны бүтэц: тооны байшин
                kinds.add("bond")
                n = it["n"]
                maxn = max(maxn, n)
                pairs = [(a, n - a) for a in range(1, n)] if ty == "bond" else [(it["a"], n - it["a"])]
                for a, b in pairs:
                    problems.append({"t": [str(n), "→", str(a), "ба", str(b)],
                                     "h": 2 if ty == "bondq" and it.get("hide") == "a" else 4,
                                     "emoji": "",   # «ба» үгтэй тул утсанд нэг мөрөнд багтаана
                                     "a": N(f"{M.cap(NOM[n])} бол {NOM[a]} ба {NOM[b]}.")})
                continue
            if ty == "term":   # илэрхийлэл, утга: энгийн бодлого шиг
                ty = "expr"
            if ty == "tenfill":   # аравт шилжиж нэмэх: энгийн нэмэх бодлого
                ty = "add"
            if ty == "tentake":   # аравт шилжиж хасах: энгийн хасах бодлого
                ty = "sub"
            kinds.add(ty if ty != "expr" else ("compare" if it["op"] in "<>=" else "sub" if it["op"] != "+" else "add"))
            for k in ("n", "a", "b", "to", "from"):
                if isinstance(it.get(k), int):
                    maxn = max(maxn, it[k])
            e = it.get("emoji", "")
            if ty == "number":
                say = it.get("say") or (f"{M.cap(ATTR[it['n']])} {it['obj']}." if it.get("obj") else "")
                nums.append({"n": it["n"], "word": NOM[it["n"]], "emoji": e, "sa": N(say) if say else ""})
            elif ty in ("add", "sub") or (ty == "expr" and it["op"] in "+−-"):
                op = "+" if ty == "add" or it.get("op") == "+" else "−"
                a, b = it["a"], it["b"]
                c = a + b if op == "+" else a - b
                problems.append({"t": [str(a), op, str(b), "=", str(c)], "h": 4,
                                 "emoji": e if max(a, b, c) < 10 else "",   # хоёр оронтой тоо: утсанд нэг мөрөнд
                                 "a": N(expr_sentence(a, op, b, c))})
            elif ty == "compare" or (ty == "expr" and it["op"] in "<>="):
                a, b = it["a"], it["b"]
                problems.append({"t": [str(a), cmp_sign(a, b), str(b)], "h": 1, "emoji": e,
                                 "a": N(expr_sentence(a, "<", b))})
            elif ty == "split":
                n, a, b = it["n"], it["a"], it["b"]
                problems.append({"t": [str(n), "→", str(a), "ба", str(b)], "h": 4, "emoji": "",   # утсанд нэг мөрөнд
                                 "a": N(it.get("say") or f"{M.cap(NOM[n])} бол {NOM[a]} ба {NOM[b]}.")})
    if "ordinal" in kinds:
        game = "ordinal"
    elif "neighbor" in kinds:
        game = "neighbor"
    elif "bond" in kinds:
        game = "split"
    elif "line" in kinds:
        game = "line"
    elif "missing" in kinds:
        game = "missing"
    elif {"add", "sub"} <= kinds or ("compare" in kinds and ({"add", "sub"} & kinds)):
        game = "mix"
    elif "add" in kinds:
        game = "add"
    elif "sub" in kinds:
        game = "sub"
    elif "compare" in kinds:
        game = "compare"
    elif "split" in kinds:
        game = "split"
    else:
        game = "count"
    return {
        "chips": [str(c) for c in cfg["chips"]], "new_chips": [str(c) for c in cfg.get("new_chips", [])],
        "topic": cfg["topic"], "nums": nums, "problems": problems,
        "game": {"kind": cfg.get("game", game), "max": max(3, min(20, cfg.get("game_max", maxn)))},
        "num_audio": [R(M.cap(w) + ".") for w in NOM],
        **({"ord_audio": [R(M.cap(w) + ".") if w else "" for w in ORD], "ord_q_audio": N("Хэд дэх вэ?")}
           if "ordinal" in kinds else {}),
        "q_audio": N("Хэд байна?"),
        "cmp_audio": {"<": N("Бага."), ">": N("Их."), "=": N("Тэнцүү.")},
    }


def build_lesson(path):
    cfg = M.load_cfg(path)
    M.validate(cfg)
    name = M.lesson_id(path)
    tts = M.TTS(cfg, os.path.join(ROOT, ".tts_cache"))
    lesson = M.lesson_class(cfg)(cfg, tts)
    rn, rr = lesson.rn, lesson.rr

    def audio(text, rate):
        tts.pending.add((text, rate))
        return "audio/" + os.path.splitext(os.path.basename(tts.path(text, rate)))[0] + ".mp3"

    def R(text):  # уншлагын хурдаар
        return audio(text, rr)

    def N(text):  # тайлбарын хурдаар
        return audio(text, rn)

    if cfg.get("type") == "math":
        data = {"id": name, "subject": cfg.get("subject", "math"), "type": "math", "grade": cfg.get("grade", 1),
                "number": cfg.get("lesson_number"), "title": cfg.get("title", ""),
                "youtube_id": cfg.get("youtube_id", ""), "video": "", "glyph": cfg.get("glyph", ""),
                **math_data(cfg, R, N)}
        return finish(data, tts, name)

    letters = cfg["letters"]
    info = cfg.get("letter_info", {})
    data = {
        "id": name,
        "subject": cfg.get("subject", "mongol"),
        "type": cfg.get("type", "reading"),
        "grade": cfg.get("grade", 1),
        "number": cfg.get("lesson_number"),
        "title": cfg.get("title", "Уншиж сурцгаая!"),
        "letters": letters,
        "new": cfg.get("new_letters", ""),
        "youtube_id": cfg.get("youtube_id", ""),
        "video": "",
        "topic": cfg.get("topic", "") if not cfg.get("new_letters") else "",
        "glyph": cfg.get("glyph", ""),
        "letter_cards": [],
        "syllables": [[{"t": s, "a": R(M.cap(s) + ".")} for s in g] for g in lesson.syllable_groups()],
        "words": [],
        "sentences": [],
        "listen": [],
    }
    for ch in cfg.get("letter_list") or letters:
        i = info.get(ch, {})
        card = {"ch": ch, "a": N(i.get("say") or letter_say(ch))}
        if i.get("tile"):
            card["tile"] = i["tile"]
        if i.get("example"):
            card.update(example=i["example"], emoji=i.get("emoji", ""), ea=R(M.cap(i["example"]) + "."),
                        listen=bool(i.get("listen")))
            if len(ch) > 1:   # аа, оо: жишээ үгэнд тодруулах байрлал
                card["ehl"] = [k for a, b in M.spans(i["example"].lower(), ch) for k in range(a, b)]
        data["letter_cards"].append(card)
    toks = M.listen_tokens(cfg)
    if cfg.get("listen_hint"):
        data["listen_hint"] = cfg["listen_hint"]
    for w in cfg.get("listen_words", []):   # сонсоод олох үгс: шинэ үсэг (эсвэл аа, оо)-г тодруулна
        hl = sorted({k for tk in toks for a, b in M.spans(w["w"].lower(), tk) for k in range(a, b)})
        data["listen"].append({"w": w["w"], "a": R(M.cap(w["w"]) + "."), "emoji": w.get("emoji", ""), "hl": hl})
    for w in cfg.get("words", []):
        syl = w.get("syl") or [w["w"]]
        item = {"w": w["w"], "a": R(M.cap(w["w"]) + "."), "emoji": w.get("emoji", ""),
                "syl": [{"t": s, "a": R(M.cap(s) + ".")} if len(syl) > 1 else {"t": s} for s in syl]}
        if w.get("explain"):
            item.update(explain=w["explain"], xa=N(w["explain"]))
        data["words"].append(item)
    story = cfg.get("story")
    if story:
        data["story_title"] = story["title"]
        data["story_emoji"] = story.get("emoji", "")
    for s, is_story in [(x, False) for x in cfg.get("sentences", [])] + [(x, True) for x in (story or {}).get("sentences", [])]:
        toks = s["s"].split(" ")
        words = []
        for tk in toks:
            rb = M.rebus(tk)   # зурган үг: дүрсийг харуулж, нэрийг нь уншина
            words.append({"t": rb[1] + rb[2], "a": R(M.cap(rb[0]) + ".")} if rb else
                         {"t": tk, "a": R(M.cap(tk.strip(",.!?:")) + ".")})
        data["sentences"].append({
            "s": M.plain(s["s"]), "a": R(M.plain(s["s"])), "emoji": s.get("emoji", ""), "story": is_story,
            "words": words,
        })
    # тоглоомд ашиглах үгс (давхардалгүй)
    pool = {w["w"]: w for w in data["words"]}
    for q in cfg.get("quiz", []):
        if q not in pool:
            pool[q] = {"w": q, "a": R(M.cap(q) + "."), "emoji": ""}
    data["game"] = [{"w": w["w"], "a": w["a"], "emoji": w.get("emoji", "")} for w in pool.values()]
    return finish(data, tts, name)


def finish(data, tts, name):
    """Дууг бэлтгэж сайт руу хуулна, видео/зургийг холбоно."""
    tts.generate_all()
    os.makedirs(os.path.join(SITE, "audio"), exist_ok=True)
    used = set()
    for text, rate in tts.pending:
        src = tts.path(text, rate)
        dst = os.path.join(SITE, "audio", os.path.splitext(os.path.basename(src))[0] + ".mp3")
        if not os.path.exists(dst) and tts.dry:
            continue   # туршилт: дуу үүсгээгүй
        if not os.path.exists(dst):
            if src.endswith(".mp3"):
                shutil.copy2(src, dst)
            else:  # Chimege WAV -> вэбэд хөнгөн MP3
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-b:a", "64k", dst], check=True)
        used.add(os.path.basename(dst))
    vid = os.path.join(ROOT, "videos", name + ".mp4")
    site_vid = os.path.join(SITE, "videos", name + ".mp4")
    if data["youtube_id"]:  # YouTube-ээс тоглуулна, сайтад MP4 хадгалах шаардлагагүй
        if os.path.exists(site_vid):
            os.remove(site_vid)
    elif os.path.exists(vid):
        os.makedirs(os.path.join(SITE, "videos"), exist_ok=True)
        shutil.copy2(vid, site_vid)
        data["video"] = f"videos/{name}.mp4"
    thumb = os.path.join(ROOT, "youtube", name + "_thumbnail.png")
    if os.path.exists(thumb):
        os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
        shutil.copy2(thumb, os.path.join(SITE, "img", name + ".png"))
        data["poster"] = f"img/{name}.png"
    data["_audio"] = sorted(used)
    return data


def added_time(path):
    """Хичээл анх git-д орсон хугацаа (эсвэл файлын огноо)."""
    r = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path],
                       capture_output=True, text=True, cwd=ROOT)
    out = r.stdout.split()
    return int(out[-1]) if out else int(os.path.getmtime(path))


# Үсгийн нэр (usgiin_duudlaga.md): тухайн хичээлийн letter_info-д байхгүй, өмнө үзсэн үсгийн картад
LETTER_NAMES = {"й": "Хагас и", "м": "Эм", "с": "Эс", "р": "Эр", "х": "Хэ", "в": "Вэ", "л": "Эл", "н": "Эн",
                "г": "Гэ", "д": "Дэ", "т": "Тэ", "б": "Бэ", "ц": "Цэ", "ч": "Чэ", "з": "Зэ", "ж": "Жэ",
                "п": "Пэ", "к": "Ка", "ф": "Фэ", "щ": "Шчэ"}
SIGN_NAMES = {"ь": "Зөөлний тэмдэг.", "ъ": "Хатуугийн тэмдэг."}


def letter_say(ch):
    return SIGN_NAMES.get(ch) or f"{LETTER_NAMES.get(ch, ch.upper())} үсэг."


def published(path):
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    return bool(cfg.get("youtube_id") or cfg.get("facebook_id"))


def main():
    paths = sorted(glob.glob(os.path.join(ROOT, "lessons", "**", "*.json"), recursive=True))
    paths = [p for p in paths if published(p)]   # бэлдэж буй (YouTube, Facebook-т ороогүй) хичээлийг сайтад гаргахгүй
    lessons = [build_lesson(p) for p in paths]
    for d, p in zip(lessons, paths):   # "Шинэ хичээлүүд" жагсаалтад: нэмэгдсэн дараалал
        d["added"] = added_time(p)
    used = set()
    for d in lessons:
        used.update(d.pop("_audio"))
    adir = os.path.join(SITE, "audio")
    stale = [f for f in os.listdir(adir) if f not in used]
    for f in ([] if os.environ.get("TTS_DRY") == "1" else stale):   # хэрэглэгдэхээ больсон хуучин дуу
        os.remove(os.path.join(adir, f))
    lessons.sort(key=lambda d: (d["grade"], d["subject"], d["number"] or 0))
    os.makedirs(os.path.join(SITE, "data"), exist_ok=True)
    with open(os.path.join(SITE, "data", "lessons.js"), "w", encoding="utf-8") as f:
        f.write("// build_site.py-аар үүсгэсэн. Гараар засах шаардлагагүй.\n")
        f.write("window.LESSONS = ")
        json.dump(lessons, f, ensure_ascii=False, indent=1)
        f.write(";\n")
    stamp_assets()
    print(f"Бэлэн: {len(lessons)} хичээл -> site/")


def stamp_assets():
    """index.html дахь css/js холбоосонд агуулгын хэш (?v=...) нэмнэ: хөтөч хуучин хуулбар ашиглахгүй."""
    import hashlib
    import re
    page = os.path.join(SITE, "index.html")
    html = open(page, encoding="utf-8").read()

    def repl(m):
        path = os.path.join(SITE, m.group(2))
        h = hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]
        return f'{m.group(1)}="{m.group(2)}?v={h}"'
    new = re.sub(r'(href|src)="((?:style\.css|app\.js|data/lessons\.js|data/support\.js))(?:\?v=[0-9a-f]+)?"', repl, html)
    if new != html:
        open(page, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main()
