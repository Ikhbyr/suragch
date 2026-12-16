"""1-р ангийн математикийн хичээлийн видео. make_lesson.py нь "type": "math" JSON-д үүнийг ашиглана.

JSON бүтэц (lessons/1/math/hicheel_01.json):
  "chips": ["1","2","3"], "new_chips": [...]   видеоны баруун дээд буланд, thumbnail дээр
  "topic": "1, 2, 3 тоо"                        гарчиг, тайлбарт
  "sections": [{"key", "title", "emoji", "say", "items": [{"type": ...}, ...]}]

Хэсгийн төрлүүд (items[].type):
  number   {n, emoji, obj?, say?}          шинэ тоотой танилцах: цифр + n зүйл тоолно
  count    {n, emoji}                      зүйлсийг нэг нэгээр тоолно
  howmany  {n, emoji}                      "Хэд байна?" асуулт, 3 хүртэл хүлээгээд хариулна
  sequence {from, to, emoji?, rocket?}     тооны шулуун дээр үсэрч тоолно (буцаж тоолж болно)
  missing  {seq: [1,2,null,4]}             алга болсон тоог олох асуулт
  sign     {sym, word, say, emoji?}        >, <, =, +, − тэмдэгтэй танилцах
  compare  {a, b, emoji, obj}              хоёр эгнээг харьцуулна, тэмдэг гаргана
  split    {n, a, b, emoji}                тоог хоёр хэсэгт задлана
  add      {a, b, emoji, obj, say1?, say2?, story?}   нэмэх (story: тоолохгүй, асуулт болгоно)
  sub      {a, b, emoji, obj, say1?, say2?, story?}   хасах
  add/sub  {..., count_on: true}       нэмэх: a-аас цааш тоолно, хасах: нэг нэгээр авч буцааж тоолно (20 хүртэл)
  jump     {..., max: 20}               20 хүртэлх тоон хэрчим
  expr     {a, op, b}                      "2 + 1 = ?" асуулт (op: + − <>)
  ordinal  {row: [emoji...], say?}         эгнээг дэс дугаараар тоолно (нэгдүгээр, хоёрдугаар...)
  which    {row, target, names?, ask?, answer?}   тэмдэглэсэн зүйл хэд дэх вэ? (target: 0-ээс)
  find     {row, n, from?, ask?, answer?}  n-р зүйлийг олох (from: "right" бол баруунаас)
  sides    {row, target, names}            зүүн, баруун талаас хэд дэх вэ
  line     {from, to, emoji, say?}         тоон хэрчим дээгүүр үсэрч тоолно
  online   {n, emoji, name}                үсрэгч хэд дээр байна вэ?
  jumpto   {n, emoji}                      n тоо хэрчим дээр хаана байна вэ?
  jump     {start, steps, emoji, name}     steps удаа үсрээд хэд дээр очих вэ? (− бол зүүн тийш)
  neighbors {n, who: [3 emoji], say?}      n-ийн бага хөрш, их хөрш (гурван байшин)
  neighbor  {n, side, who}                 хөршийг олох асуулт. side: "big", "small", "both", "mid" (дундах тоо)
  bond      {n, emoji, say?}               тооны байшин: n-ийг бүх янзаар хоёр хэсэгт хуваана (1 ба n-1 ...)
  bondq     {n, a, hide?, emoji}           тооны байшингийн асуулт: "Гурав бол нэг ба хэд?" (hide: "a" | "b")
  term      {a, op, b, emoji?}             "2 + 3" бол илэрхийлэл, "5" бол утга гэдгийг хаалтаар заана
  jump      {..., expr: true}              тоон хэрчмээр илэрхийлэл бодох: "4 + 3 = ?" (steps − бол хасах)
  expr      {e: "2+3-1"}                   гурван тоотой илэрхийллийн асуулт
  twostep   {e: "2+3+1"}                   гурван тоотой илэрхийллийг дарааллаар бодно: эхлээд 2+3=5, дараа нь 5+1=6
  chain     {e, emoji, obj, says?}         зургаар: зүйлс нэмэгдэж, хасагдаж, эцэст нь тоолно
  jumps     {start, steps: [3, -1], emoji} тоон хэрчмээр гурван тоотой илэрхийлэл: хоёр шат үсрэлт
  expr      {e: "3+?=5"}                   нуугдсан тоо: асуултыг уншиж, "?"-г олно ("?+2=5", "7-?=4" ч болно)
  fill      {a, c, op?, emoji, obj, says?} зургаар нуугдсан тоо: "+" бол a-аас цааш тоолж c болгоно, "−" бол c үлдтэл авна
  hopto     {start, end, emoji}            тоон хэрчим: start-аас end хүртэл хэдэн удаа үсрэх вэ?
  tenfill  {a, b, emoji, obj, say1?}    аравт шилжиж нэмэх: аравтын хүрээг дүүргээд үлдсэнийг нэмнэ (8 + 5 = 8 + 2 + 3)
  tentake  {a, b, emoji, obj, say1?}    аравт шилжиж хасах: эхлээд арав хүртэл хасаад, дараа нь үлдсэнийг хасна (13 − 5 = 13 − 3 − 2)
"""
import math
import random

import make_lesson as M
from make_lesson import (W, H, pop, ease_out, ease_in_out, clamp, dur, cap, draw_tile, draw_word,
                         draw_text_center, paste_emoji, draw_your_turn, SFX_POP, SFX_DING, SFX_TICK,
                         SFX_WHOOSH, C_WHITE, C_INK, C_HL, C_OK, C_GRAY, C_NUM, Timeline)

# Тооны үгийн хэлбэрүүд (0-10)
NOM = ["тэг", "нэг", "хоёр", "гурав", "дөрөв", "тав", "зургаа", "долоо", "найм", "ес", "арав"]
ATTR = ["тэг", "нэг", "хоёр", "гурван", "дөрвөн", "таван", "зургаан", "долоон", "найман", "есөн", "арван"]
ABL = ["тэгээс", "нэгээс", "хоёроос", "гурваас", "дөрвөөс", "таваас", "зургаагаас", "долоогоос",
       "наймаас", "есөөс", "арваас"]
COM = ["тэгтэй", "нэгтэй", "хоёртой", "гуравтай", "дөрөвтэй", "тавтай", "зургаатай", "долоотой",
       "наймтай", "естэй", "аравтай"]
ACC = ["тэгийг", "нэгийг", "хоёрыг", "гурвыг", "дөрвийг", "тавыг", "зургааг", "долоог", "наймыг",
       "есийг", "арвыг"]
GEN = ["тэгийн", "нэгийн", "хоёрын", "гурвын", "дөрвийн", "тавын", "зургаагийн", "долоогийн",
       "наймын", "есийн", "арвын"]
# 11-19: "арван" + сүүлийн тоо (тийн ялгал сүүлийн үгэнд), 20: хорь
for _forms, _twenty in ((NOM, "хорь"), (ATTR, "хорин"), (ABL, "хориос"), (COM, "хорьтой"),
                        (ACC, "хорийг"), (GEN, "хорийн")):
    _forms += ["арван " + w for w in _forms[1:10]] + [_twenty]
OPS ={"+": "нэмэх", "−": "хасах", "-": "хасах"}
# Дэс дугаар: нэгдүгээр... аравдугаар, байрын тийн ялгал (+т)
ORD = ["", "нэгдүгээр", "хоёрдугаар", "гуравдугаар", "дөрөвдүгээр", "тавдугаар", "зургадугаар",
       "долдугаар", "наймдугаар", "есдүгээр", "аравдугаар"]
ORDT = [w + "т" if w else "" for w in ORD]

SECTION_COLORS = {
    "learn": (255, 138, 60), "count": (67, 170, 80), "seq": (33, 140, 230), "compare": (150, 60, 180),
    "split": (0, 150, 160), "add": (67, 170, 80), "sub": (33, 140, 230), "quiz": (235, 70, 70),
    "story": (230, 110, 160), "order": (236, 104, 24), "sides": (150, 60, 180), "line": (0, 150, 160),
    "bond": (255, 138, 60),
}
HOUSE_COLORS = [(255, 170, 120), (255, 214, 80), (140, 200, 250)]   # бага хөрш, тоо, их хөрш
C_RING = (255, 214, 80)
C_GHOST = (205, 210, 222)


def expr_sentence(a, op, b, c=None):
    """"Хоёр нэмэх нэг тэнцүү гурав." / "Гурав таваас бага." """
    if op in "<>=":
        rel = "бага" if a < b else "их" if a > b else "тэнцүү"
        return f"{cap(NOM[a])} {COM[b] if a == b else ABL[b]} {rel}."
    return f"{cap(NOM[a])} {OPS[op]} {NOM[b]} тэнцүү {NOM[c]}."


def parse_chain(e):
    """"2+3-1" -> ([2, 3, 1], ["+", "−"])"""
    e = e.replace(" ", "").replace("-", "−")
    nums, ops, cur = [], [], ""
    for ch in e:
        if ch in "+−":
            nums.append(int(cur))
            ops.append(ch)
            cur = ""
        else:
            cur += ch
    nums.append(int(cur))
    return nums, ops


def chain_vals(nums, ops):
    """Алхам бүрийн утга: [2, 5, 4]."""
    vals = [nums[0]]
    for o, n in zip(ops, nums[1:]):
        vals.append(vals[-1] + n if o == "+" else vals[-1] - n)
    return vals


def chain_toks(nums, ops):
    toks = [str(nums[0])]
    for o, n in zip(ops, nums[1:]):
        toks += [o, str(n)]
    return toks


def chain_read(nums, ops):
    """Жишээ: "хоёр нэмэх гурав хасах нэг"."""
    w = [NOM[nums[0]]]
    for o, n in zip(ops, nums[1:]):
        w += [OPS[o], NOM[n]]
    return " ".join(w)


def chain_sentence(nums, ops):
    return f"{cap(chain_read(nums, ops))} тэнцүү {NOM[chain_vals(nums, ops)[-1]]}."


def parse_missing(e):
    """"3+?=5" -> (3, "+", 2, 5, 2): a, op, b, c ба нуугдсан хавтангийн индекс (0, 2, 4)."""
    left, right = e.replace(" ", "").replace("-", "−").split("=")
    op = "+" if "+" in left else "−"
    x, y = left.split(op)
    hidden = [x, op, y, "=", right].index("?")
    a, b, c = (None if v == "?" else int(v) for v in (x, y, right))
    if a is None:
        a = c - b if op == "+" else c + b
    elif b is None:
        b = c - a if op == "+" else a - c
    else:
        c = a + b if op == "+" else a - b
    return a, op, b, c, hidden


def missing_question(a, op, b, c, hidden):
    """"Гурав дээр хэдийг нэмбэл тав болох вэ?" """
    if hidden == 4:
        return f"{cap(NOM[a])} {OPS[op]} {NOM[b]} хэд вэ?"
    if op == "+":
        return (f"{cap(NOM[a])} дээр хэдийг нэмбэл {NOM[c]} болох вэ?" if hidden == 2 else
                f"Хэд дээр {ACC[b]} нэмбэл {NOM[c]} болох вэ?")
    return (f"{cap(ABL[a])} хэдийг хасвал {NOM[c]} болох вэ?" if hidden == 2 else
            f"Хэдээс {ACC[b]} хасвал {NOM[c]} болох вэ?")


def cmp_sign(a, b):
    return "<" if a < b else ">" if a > b else "="


def obj_grid(n, cx, cy, size, per_row=5, gap=0.25):
    """n зүйлийг 5-аар эгнээлж байрлуулна (арвын хүрээ шиг)."""
    step = size * (1 + gap)
    rows = [min(per_row, n - i) for i in range(0, n, per_row)]
    pos = []
    y0 = cy - (len(rows) - 1) * step / 2
    for r, k in enumerate(rows):
        x0 = cx - (k - 1) * step / 2
        pos += [(x0 + j * step, y0 + r * step) for j in range(k)]
    return pos


def ring(d, x, y, r, color=C_RING, width=7):
    d.ellipse([x - r, y - r, x + r, y + r], outline=color, width=width)


def label(d, text, x, y, size=34, fill=C_NUM):
    r = size * 0.75
    d.ellipse([x - r, y - r, x + r, y + r], fill=C_WHITE, outline=(240, 220, 190), width=3)
    draw_word(d, text, x, y, size, color=fill)


def ord_label(d, n, x, y, size=30, scale=1.0, fill=C_WHITE, outline=(240, 220, 190)):
    """"3-р" шошго (дэс дугаар)."""
    if scale <= 0.05:
        return
    size *= scale
    text = f"{n}-р"
    w = M.word_width(text, size) + size * 0.7
    h = size * 1.35
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], int(h / 2), fill=fill,
                        outline=outline, width=3)
    draw_word(d, text, x, y, size, ref="0")


def row_layout(k, cy=320):
    """Эгнээний байрлал: k зүйл дэлгэцийн өргөнд багтана."""
    step = min(150, (W - 220) / k)
    size = min(105, step * 0.66)
    xs = [W / 2 + (i - (k - 1) / 2) * step for i in range(k)]
    return xs, cy, size


class MathLesson(M.Lesson):
    def __init__(self, cfg, tts):
        self.cfg, self.tts = cfg, tts
        self.rn, self.rr = tts.rn, tts.rr
        self.extra = cfg.get("repeat_extra", 0.0)
        self.tl = Timeline()
        self.chapters = [(0.0, "Эхлэл")]
        self.chips, self.new_chips = M.overlay_tokens(cfg)

    def num(self, n):
        return self.read(cap(NOM[n]) + ".")

    # -- нийтлэг -------------------------------------------------------
    def intro(self):
        tl, cfg = self.tl, self.cfg
        narr = self.say(cfg["intro"])
        chips = self.chips
        t_l, step = 1.3, 0.3
        tl.sound(0.1, SFX_WHOOSH)
        tl.sound(0.7, narr)
        for i in range(len(chips)):
            tl.sound(t_l + i * step, SFX_POP)
        length = max(0.7 + dur(narr), t_l + len(chips) * step) + 1.2
        cell = min(112, (W - 200) / len(chips) - 18)
        pos = M.grid(len(chips), 520, cell, 18, maxrow=12)
        title, num = cfg.get("title", "Тоолж сурцгаая!"), cfg.get("lesson_number")

        def draw(fr, d, t):
            s = pop(t, 0.1, 0.6)
            draw_text_center(d, title, W / 2, 190, 90 * s, (255, 112, 40), stroke=9 * s, stroke_fill=C_WHITE)
            paste_emoji(fr, "🔢", W / 2 - 520, 190, 105 * pop(t, 0.4))
            paste_emoji(fr, "✏️", W / 2 + 520, 190, 105 * pop(t, 0.5))
            if num:
                draw_text_center(d, f"{num}-р хичээл: {cfg['topic']}", W / 2, 320, 46 * pop(t, 0.6), C_INK)
            for i, ch in enumerate(chips):
                x, y = pos[i]
                draw_tile(d, ch, x, y, cell, cell, scale=pop(t, t_l + i * step),
                          text_size=cell * (0.62 if len(ch) <= 2 else 0.4),
                          fill=(255, 244, 196) if ch in self.new_chips else C_WHITE)
        tl.add(length, draw, overlay=False)

    def section(self, sec):
        tl = self.tl
        color = SECTION_COLORS.get(sec.get("key"), (100, 100, 100))
        self.chapters.append((tl.t, sec["title"]))
        tl.section = (sec["title"], color)
        narr = self.say(sec["say"])
        tl.sound(0.0, SFX_WHOOSH)
        tl.sound(0.6, narr)
        length = 0.6 + dur(narr) + 0.7

        def draw(fr, d, t):
            bw = W * 0.86 * ease_out(t / 0.5)
            if bw > 20:
                d.rounded_rectangle([W / 2 - bw / 2 + 6, 300, W / 2 + bw / 2 + 6, 490], 60, fill=M.C_SHADOW)
                d.rounded_rectangle([W / 2 - bw / 2, 290, W / 2 + bw / 2, 480], 60, fill=color)
            draw_text_center(d, sec["title"], W / 2, 385, 92 * pop(t, 0.25, 0.5), C_WHITE)
            paste_emoji(fr, sec.get("emoji", ""), W / 2, 175, 140 * pop(t, 0.45))
        tl.add(length, draw, overlay=False)

    def countdown(self, d, t, t0, count=3, cx=W - 120, cy=600):
        if t < t0 or t >= t0 + count:
            return
        k = t - t0
        num, frac = count - int(k), k - int(k)
        r = 50
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C_WHITE, outline=(230, 230, 235), width=8)
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=(235, 70, 70), width=8)
        draw_text_center(d, str(num), cx, cy, 54 * (1 + 0.25 * max(0, 1 - frac * 4)), (235, 70, 70))

    def progress(self, d, idx, n, done):
        for j in range(n):
            x = W / 2 + (j - (n - 1) / 2) * 34
            fill = (235, 70, 70) if j < idx or (j == idx and done) else (225, 225, 232)
            d.ellipse([x - 10, 690 - 10, x + 10, 690 + 10], fill=fill)

    @staticmethod
    def expr_layout(toks, size):
        """Хавтан бүрийн төв x ба өргөн."""
        widths = [size * (1.15 if len(tk) > 1 else 0.95) if tk not in "+−-=<>?" else size * 0.7 for tk in toks]
        gap = 14
        x = W / 2 - (sum(widths) + gap * (len(toks) - 1)) / 2
        out = []
        for w in widths:
            out.append((x + w / 2, w))
            x += w + gap
        return out

    def expr_tiles(self, d, toks, cy, t, starts, size=118, hidden=None, ok=False):
        """"2 + 1 = 3" мөрийг хавтангаар зурна. hidden: "?" болгох индекс."""
        for i, (tk, (cx, w)) in enumerate(zip(toks, self.expr_layout(toks, size))):
            s = pop(t, starts[i]) if starts else 1
            if tk in "+−-=<>":
                draw_text_center(d, tk, cx, cy, size * 0.75 * s, C_INK)
                continue
            show = "?" if i == hidden and not ok else tk
            fill = C_OK if (i == hidden and ok) else (255, 246, 205) if i == hidden else C_WHITE
            draw_tile(d, show, cx, cy, w, size * 1.08, scale=s, text_size=size * 0.66, fill=fill,
                      color=(235, 70, 70) if show == "?" else None)

    # -- хэсгүүд --------------------------------------------------------
    def number(self, it):
        tl, n, e = self.tl, it["n"], it.get("emoji", "⭐")
        t = 0.55
        tl.sound(0.05, SFX_POP)
        a = self.num(n)
        tl.sound(t, a)
        t += dur(a) + 0.45
        counts = []
        for i in range(n):
            c = self.num(i + 1)
            tl.sound(t, SFX_POP)
            tl.sound(t + 0.1, c)
            counts.append(t)
            t += 0.1 + dur(c) + 0.25
        say = it.get("say") or (f"{cap(ATTR[n])} {it['obj']}." if it.get("obj") else "")
        if say:
            t += 0.3
            s = self.say(say)
            tl.sound(t, s)
            t += dur(s)
        length = t + 1.7 + self.extra
        t_turn = t + 0.1
        size = 118 if n <= 5 else 96
        pos = obj_grid(n, 860, 330, size)

        def draw(fr, d, tt):
            s = pop(tt, 0.05, 0.5)
            if 0.55 <= tt <= 0.55 + dur(a):
                s *= 1 + 0.04 * math.sin(2 * math.pi * 2.2 * (tt - 0.55))
            draw_tile(d, "", 330, 370, 360, 430, scale=s)
            draw_word(d, str(n), 330, 330, 250 * s)
            draw_word(d, NOM[n], 330, 515, 64 * s, color=C_INK)
            if n == 0:
                paste_emoji(fr, e, 860, 360, 230 * pop(tt, 0.9))
            for i, (x, y) in enumerate(pos):
                sc = pop(tt, counts[i])
                paste_emoji(fr, e, x, y, size * sc)
                if sc > 0.5:
                    label(d, str(i + 1), x, y + size * 0.62, 26)
            draw_your_turn(fr, tt, t_turn, length)
        tl.add(length, draw)

    def count(self, it):
        tl, n, e = self.tl, it["n"], it.get("emoji", "⭐")
        size = 118 if n <= 5 else 100
        pos = obj_grid(n, W / 2, 310, size, gap=0.5)
        rng = random.Random(n * 31 + len(e))
        pos = [(x + rng.uniform(-12, 12), y + rng.uniform(-10, 10)) for x, y in pos]
        tl.sound(0.05, SFX_POP)
        t = 0.8
        steps = []
        for i in range(n):
            c = self.num(i + 1)
            tl.sound(t, SFX_TICK)
            tl.sound(t + 0.05, c)
            steps.append(t)
            t += 0.05 + dur(c) + 0.3
        t += 0.2
        fin = self.say(f"Бүгд {NOM[n]}.")
        t_fin = t
        tl.sound(t_fin, SFX_DING)
        tl.sound(t_fin + 0.1, fin)
        t = t_fin + 0.1 + dur(fin)
        length = t + 1.6 + self.extra

        def draw(fr, d, tt):
            for i, (x, y) in enumerate(pos):
                on = i < len(steps) and tt >= steps[i]
                if on:
                    d.ellipse([x - size * 0.62, y - size * 0.62, x + size * 0.62, y + size * 0.62],
                              fill=(255, 245, 205))
                paste_emoji(fr, e, x, y, size * pop(tt, 0.05 + i * 0.05) * (1.12 if on and tt - steps[i] < 0.3 else 1))
                if on:
                    label(d, str(i + 1), x, y - size * 0.72, 28)
            if tt >= t_fin:
                s = pop(tt, t_fin)
                draw_tile(d, str(n), W / 2, 600, 150, 140, scale=s, text_size=100, fill=C_OK)
            draw_your_turn(fr, tt, t_fin + 0.2, length)
        tl.add(length, draw)

    def howmany(self, it, idx, total):
        tl, n, e = self.tl, it["n"], it.get("emoji", "⭐")
        size = 112 if n <= 5 else 96
        pos = obj_grid(n, W / 2, 290, size)
        q = self.say("Хэд байна?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.4, q)
        t0 = 0.4 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + 3
        a = self.num(n)
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.3 + self.extra / 2

        def draw(fr, d, tt):
            for i, (x, y) in enumerate(pos):
                paste_emoji(fr, e, x, y, size * pop(tt, 0.05 + i * 0.04))
            ok = tt >= t_rev
            draw_tile(d, str(n) if ok else "?", W / 2, 575, 150, 140, scale=pop(tt, 0.3), text_size=100,
                      fill=C_OK if ok else C_WHITE, color=None if ok else (235, 70, 70))
            if ok:
                paste_emoji(fr, "⭐", W / 2 + 85, 515, 80 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def sequence(self, it):
        tl = self.tl
        a, b = it["from"], it["to"]
        nums = list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))
        e = it.get("emoji", "🐸")
        k = len(nums)
        order = sorted(nums)
        cell = min(125, (W - 120) / k - 12)
        xs = [W / 2 + (i - (k - 1) / 2) * (cell + 12) for i in range(k)]
        xpos = {v: xs[order.index(v)] for v in nums}
        tl.sound(0.05, SFX_POP)
        t = 0.9
        steps = []
        for v in nums:
            c = self.num(v)
            tl.sound(t, SFX_POP)
            tl.sound(t + 0.3, c)
            steps.append(t)
            t += 0.3 + dur(c) + 0.25
        t_end = t
        if it.get("rocket"):
            tl.sound(t_end, SFX_WHOOSH)
            t += 1.6
        length = t + 1.4 + self.extra
        cy = 450

        def hop_pos(tt):
            if tt < steps[0]:
                return xpos[nums[0]] - (cell + 12) * (1 if a <= b else -1), cy - cell * 0.95
            i = max(j for j, st in enumerate(steps) if st <= tt)
            p = clamp((tt - steps[i]) / 0.3)
            x1 = xpos[nums[i]]
            x0 = xpos[nums[i - 1]] if i else x1 - (cell + 12) * (1 if a <= b else -1)
            return x0 + (x1 - x0) * ease_in_out(p), cy - cell * 0.95 - math.sin(p * math.pi) * cell * 0.9

        def draw(fr, d, tt):
            d.line([xs[0] - cell * 0.7, cy + cell * 0.62, xs[-1] + cell * 0.7, cy + cell * 0.62],
                   fill=(190, 198, 215), width=6)
            for v in nums:
                i = nums.index(v)
                on = tt >= steps[i]
                cur = on and (i == len(nums) - 1 or tt < steps[i + 1])
                draw_tile(d, str(v), xpos[v], cy, cell, cell * 1.05, scale=pop(tt, 0.05 + order.index(v) * 0.04),
                          text_size=cell * 0.62, fill=C_HL if cur else (255, 246, 205) if on else C_WHITE)
            if it.get("rocket") and tt >= t_end:
                p = (tt - t_end) / 1.6
                paste_emoji(fr, "🚀", W / 2, 260 - 600 * ease_in_out(p) ** 2, 170)
                paste_emoji(fr, "💨", W / 2, 380 - 300 * ease_in_out(p) ** 2, 110 * clamp(p * 3))
            else:
                if it.get("rocket"):
                    paste_emoji(fr, "🚀", W / 2, 260, 170 * pop(tt, 0.2))
                x, y = hop_pos(tt)
                paste_emoji(fr, e, x, y, cell * 0.95)
            draw_your_turn(fr, tt, t_end + 0.1, length)
        tl.add(length, draw)

    def missing(self, it, idx, total):
        tl, seq = self.tl, it["seq"]
        hole = seq.index(None)
        prev = [v for v in seq if v is not None]
        ans = seq[hole - 1] + 1 if hole else seq[1] - 1
        toks = [str(v) if v is not None else str(ans) for v in seq]
        q = self.say("Аль тоо алга байна?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.4, q)
        t0 = 0.4 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + 3
        a = self.num(ans)
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.3 + self.extra / 2
        cell = min(130, (W - 160) / len(seq) - 16)
        xs = [W / 2 + (i - (len(seq) - 1) / 2) * (cell + 16) for i in range(len(seq))]
        del prev

        def draw(fr, d, tt):
            ok = tt >= t_rev
            for i, tk in enumerate(toks):
                h = i == hole
                draw_tile(d, "?" if h and not ok else tk, xs[i], 360, cell, cell * 1.1,
                          scale=pop(tt, 0.05 + i * 0.05), text_size=cell * 0.62,
                          fill=C_OK if h and ok else (255, 246, 205) if h else C_WHITE,
                          color=(235, 70, 70) if h and not ok else None)
            if ok:
                paste_emoji(fr, "⭐", xs[hole] + cell * 0.45, 360 - cell * 0.6, 70 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def sign(self, it):
        tl = self.tl
        s = self.say(it["say"])
        tl.sound(0.05, SFX_POP)
        tl.sound(0.6, s)
        length = 0.6 + dur(s) + 1.5 + self.extra
        ex = it.get("example")   # [3, 5]

        def draw(fr, d, tt):
            sc = pop(tt, 0.05, 0.5)
            draw_tile(d, "", 380, 360, 340, 340, scale=sc)
            draw_text_center(d, it["sym"], 380, 345, 230 * sc, (235, 70, 70) if it["sym"] in "<>" else C_INK)
            draw_text_center(d, it["word"], 880, 250, 96 * pop(tt, 0.4), C_INK)
            if it.get("emoji"):
                paste_emoji(fr, it["emoji"], 880, 420, 150 * pop(tt, 0.7))
            if ex:
                self.expr_tiles(d, [str(ex[0]), it["sym"], str(ex[1])], 590, tt, [1.0, 1.2, 1.4], size=90)
        tl.add(length, draw)

    def compare(self, it):
        tl, a, b = self.tl, it["a"], it["b"]
        e, eb, obj = it.get("emoji", "🍎"), it.get("emoji_b", it.get("emoji", "🍎")), it.get("obj", "")
        m = max(a, b)
        step = min(108, (W - 360) / max(1, m))
        size = step * 0.82
        x0 = 330
        ys = (215, 395)
        tl.sound(0.05, SFX_POP)
        s1 = self.say(it.get("say1") or f"Дээр {ATTR[a]} {obj} байна.")
        s2 = self.say(it.get("say2") or f"Доор {ATTR[b]} {obj} байна.")
        t1 = 0.5
        tl.sound(t1, s1)
        t2 = t1 + dur(s1) + 0.4
        tl.sound(t2, s2)
        t_match = t2 + dur(s2) + 0.3
        tl.sound(t_match, SFX_WHOOSH)
        t_sign = t_match + 1.3
        res = self.say(expr_sentence(a, "<", b))
        tl.sound(t_sign, SFX_DING)
        tl.sound(t_sign + 0.15, res)
        length = t_sign + 0.15 + dur(res) + 1.7 + self.extra

        def draw(fr, d, tt):
            for r, (k, em, ts) in enumerate(((a, e, t1), (b, eb, t2))):
                y = ys[r]
                draw_tile(d, str(k), 150, y, 120, 120, scale=pop(tt, ts), text_size=80)
                for i in range(k):
                    x = x0 + i * step
                    extra = i >= min(a, b) and tt >= t_match + 0.8
                    if extra:
                        d.ellipse([x - size * 0.6, y - size * 0.6, x + size * 0.6, y + size * 0.6], fill=(255, 236, 160))
                    paste_emoji(fr, em, x, y, size * pop(tt, ts + i * 0.06))
            if tt >= t_match:
                p = clamp((tt - t_match) / 0.8)
                for i in range(min(a, b)):
                    x = x0 + i * step
                    yb = ys[0] + size * 0.55 + (ys[1] - ys[0] - size * 1.1) * ease_out(p)
                    d.line([x, ys[0] + size * 0.55, x, yb], fill=(120, 130, 160), width=5)
            if tt >= t_sign - 0.2:
                st = t_sign - 0.2
                self.expr_tiles(d, [str(a), cmp_sign(a, b), str(b)], 590, tt, [st, st + 0.25, st + 0.1], size=100)
            draw_your_turn(fr, tt, t_sign + 0.2 + dur(res), length)
        tl.add(length, draw)

    def split(self, it, idx=None, total=None):
        tl, n, a, b = self.tl, it["n"], it["a"], it["b"]
        quiz = idx is not None
        e = it.get("emoji", "🔵")
        size = min(92, (W - 360) / n * 0.7)
        step = size * 1.42
        tl.sound(0.05, SFX_POP)
        na = self.num(n)
        tl.sound(0.4, na)
        t_split = 0.4 + dur(na) + 0.5
        tl.sound(t_split, SFX_WHOOSH)
        sen = self.say(it.get("say") or f"{cap(NOM[n])} бол {NOM[a]} ба {NOM[b]}.")
        t_say = t_split + 1.0
        t0 = t_rev = None
        if quiz:   # баруун талын тоог нууж, 3 хүртэл хүлээнэ
            t0 = t_split + 1.2
            for k in range(3):
                tl.sound(t0 + k, SFX_TICK)
            t_rev = t0 + 3
            tl.sound(t_rev, SFX_DING)
            t_say = t_rev + 0.15
        tl.sound(t_say, sen)
        length = t_say + dur(sen) + 1.8 + self.extra
        top, bl, br = (W / 2, 140), (W / 2 - 290, 590), (W / 2 + 290, 590)

        def draw(fr, d, tt):
            p = ease_in_out((tt - t_split) / 0.8) if tt > t_split else 0
            if tt > t_split + 0.3:
                q = ease_out((tt - t_split - 0.3) / 0.6)
                for (x1, y1) in (bl, br):
                    d.line([top[0], top[1] + 60, top[0] + (x1 - top[0]) * q, top[1] + 60 + (y1 - 60 - top[1] - 60) * q],
                           fill=(150, 160, 185), width=6)
            draw_tile(d, str(n), *top, 130, 120, scale=pop(tt, 0.05), text_size=84)
            x_start = W / 2 - (n - 1) * step / 2
            for i in range(n):
                x = x_start + i * step + (-110 if i < a else 110) * p
                paste_emoji(fr, e, x, 350, size * pop(tt, 0.1 + i * 0.05))
            if tt > t_split + 0.7:
                s = pop(tt, t_split + 0.7)
                draw_tile(d, str(a), *bl, 130, 120, scale=s, text_size=84, fill=(255, 246, 205))
                hide = quiz and tt < t_rev
                draw_tile(d, "?" if hide else str(b), *br, 130, 120, scale=s, text_size=84,
                          fill=C_OK if quiz and not hide else (255, 246, 205),
                          color=(235, 70, 70) if hide else None)
                draw_text_center(d, "ба", W / 2, 590, 50 * s, C_INK)
            if quiz:
                self.countdown(d, tt, t0)
                self.progress(d, idx, total, tt >= t_rev)
            draw_your_turn(fr, tt, t_say + dur(sen) + 0.1, length)
        tl.add(length, draw)

    def _arith(self, it, op, idx=None, total=None):
        """Нэмэх, хасах: зүйлсээр харуулж, тоолоод, илэрхийлэл бичнэ. story=True бол асуулт болгоно."""
        tl, a, b = self.tl, it["a"], it["b"]
        c = a + b if op == "+" else a - b
        e, obj = it.get("emoji", "🍎"), it.get("obj", "")
        story = it.get("story")
        add = op == "+"
        size = 92 if max(a, b, c) <= 5 else 78
        if add:   # хоёр бүлэг "+"-ийн хоёр талд, дэлгэцэнд багтахаар жижигрүүлнэ
            def width(k, sz):
                return (min(k, 5) - 1) * sz * 1.45 + sz
            plus = 130
            while width(a, size) + width(b, size) + plus > W - 140 and size > 40:
                size -= 2
            wa, wb = width(a, size), width(b, size)
            pa = obj_grid(a, W / 2 - plus / 2 - wa / 2, 290, size, gap=0.45)
            pb = obj_grid(b, W / 2 + plus / 2 + wb / 2, 290, size, gap=0.45)
        else:
            pa = obj_grid(a, W / 2, 290, size, gap=0.45)
            pb = []
        tl.sound(0.05, SFX_POP)
        s1 = self.say(it.get("say1") or f"{cap(ATTR[a])} {obj} байна.")
        t1 = 0.5
        tl.sound(t1, s1)
        t2 = t1 + dur(s1) + 0.4
        s2 = self.say(it.get("say2") or (f"Дахиад {ATTR[b]} {obj} нэмэгдлээ." if add else f"Үүнээс {ACC[b]} нь авъя."))
        tl.sound(t2, SFX_WHOOSH)
        tl.sound(t2 + 0.3, s2)
        t = t2 + 0.3 + dur(s2) + 0.4
        counted = list(pa) + list(pb) if add else pa[:c]
        steps = []
        marks = {}    # зүйлийн индекс -> (тоолох мөч, шошго)
        leave = {}    # хасах: зүйл бүрийн явах мөч
        if story and it.get("question"):
            q = self.say(it["question"])
            tl.sound(t, q)
            t += dur(q) + 0.3
        if it.get("count_on") and not story:   # нэмэх: a-аас цааш, хасах: нэг нэгээр авч буцааж тоолно
            q = self.say(f"{cap(ABL[a])} цааш тоолъё." if add else f"{cap(ABL[a])} буцааж тоолъё.")
            tl.sound(t, q)
            t += dur(q) + 0.3
            for j in range(b):
                v = a + 1 + j if add else a - 1 - j
                cl = self.num(v)
                tl.sound(t, SFX_TICK if add else SFX_WHOOSH)
                tl.sound(t + 0.05, cl)
                if add:
                    marks[a + j] = (t, v)
                else:
                    leave[a - 1 - j] = t
                t += 0.05 + dur(cl) + 0.35
            t += 0.3
        elif not story:
            q = self.say("Бүгд хэд болов? Тоолъё." if add else
                         "Хэд үлдэв? Тоолъё." if c else "Хэд үлдэв? Юу ч үлдсэнгүй.")
            tl.sound(t, q)
            t += dur(q) + 0.3
            for i in range(len(counted)):
                cl = self.num(i + 1)
                tl.sound(t, SFX_TICK)
                tl.sound(t + 0.05, cl)
                steps.append(t)
                marks[i] = (t, i + 1)
                t += 0.05 + dur(cl) + 0.22
            t += 0.3
        toks = [str(a), "+" if add else "−", str(b), "=", str(c)]
        t_expr = t
        starts = [t_expr + i * 0.25 for i in range(5)]
        for st in starts:
            tl.sound(st, SFX_POP)
        t_rev = None
        if story:
            t0 = t_expr + 1.4
            for k in range(3):
                tl.sound(t0 + k, SFX_TICK)
            t_rev = t0 + 3
            tl.sound(t_rev, SFX_DING)
            t_say = t_rev + 0.15
        else:
            t_say = t_expr + 1.4
        sen = self.say(expr_sentence(a, op, b, c))
        tl.sound(t_say, sen)
        t = t_say + dur(sen)
        length = t + 1.7 + self.extra

        def draw(fr, d, tt):
            # эхний бүлэг
            for i, (x, y) in enumerate(pa):
                gone = (not add) and i >= c
                lt = leave.get(i, t2)
                if gone and tt >= lt:
                    p = ease_in_out((tt - lt) / 0.9)
                    r = size * 0.5
                    d.ellipse([x - r, y - r, x + r, y + r], outline=C_GHOST, width=5)
                    if p < 1:
                        paste_emoji(fr, e, x + 700 * p ** 2, y - 260 * p, size * (1 - 0.3 * p))
                    continue
                on = i in marks and tt >= marks[i][0]
                if on:
                    d.ellipse([x - size * 0.6, y - size * 0.6, x + size * 0.6, y + size * 0.6], fill=(255, 245, 205))
                paste_emoji(fr, e, x, y, size * pop(tt, t1 - 0.3 + i * 0.05))
                if on:
                    label(d, str(marks[i][1]), x, y - size * 0.7, 26)
            if it.get("count_on") and add and tt >= t2:   # эхний бүлгийн тоо
                ys = [y for _, y in pa]
                draw_tile(d, str(a), (min(x for x, _ in pa) + max(x for x, _ in pa)) / 2, max(ys) + size * 1.05,
                          84, 70, scale=pop(tt, t2), text_size=48, fill=(255, 246, 205))
            # нэмэгдэх бүлэг
            if add and tt >= t2:
                draw_text_center(d, "+", W / 2, 280, 110 * pop(tt, t2), C_INK)
                for j, (x, y) in enumerate(pb):
                    p = ease_out((tt - t2 - j * 0.08) / 0.7)
                    k = len(pa) + j
                    on = k in marks and tt >= marks[k][0]
                    xx = x + (W - x + 100) * (1 - p)
                    if on:
                        d.ellipse([xx - size * 0.6, y - size * 0.6, xx + size * 0.6, y + size * 0.6], fill=(255, 245, 205))
                    paste_emoji(fr, e, xx, y, size)
                    if on:
                        label(d, str(marks[k][1]), xx, y - size * 0.7, 26)
            if tt >= t_expr:
                self.expr_tiles(d, toks, 590, tt, starts, size=104,
                                hidden=4 if story else None, ok=(not story) or tt >= t_rev)
            if story:
                self.countdown(d, tt, t_expr + 1.4)
                if idx is not None:
                    self.progress(d, idx, total, t_rev is not None and tt >= t_rev)
            draw_your_turn(fr, tt, t_say + dur(sen) + 0.1, length)
        tl.add(length, draw)

    def expr(self, it, idx, total):
        tl = self.tl
        miss = "?" in it.get("e", "")
        if miss:
            a, op, b, c, hidden = parse_missing(it["e"])
            toks, sen = [str(a), op, str(b), "=", str(c)], expr_sentence(a, op, b, c)
        elif it.get("e"):
            nums, ops = parse_chain(it["e"])
            toks = chain_toks(nums, ops) + ["=", str(chain_vals(nums, ops)[-1])]
            hidden, sen = len(toks) - 1, chain_sentence(nums, ops)
        else:
            a, op, b = it["a"], it["op"], it["b"]
            if op in "<>=":
                toks, hidden = [str(a), cmp_sign(a, b), str(b)], 1
                sen = expr_sentence(a, "<", b)
            else:
                c = a + b if op == "+" else a - b
                toks, hidden = [str(a), op, str(b), "=", str(c)], 4
                sen = expr_sentence(a, op, b, c)
        tl.sound(0.05, SFX_POP)
        t0 = 0.8
        if miss:   # нуугдсан тоо: асуултыг уншиж өгнө
            qa = self.say(missing_question(a, op, b, c, hidden))
            tl.sound(0.5, qa)
            t0 = 0.5 + dur(qa) + 0.3
        think = it.get("think", 5 if it.get("e") else 3)   # гурван тоотой бол удаан бодно
        for k in range(think):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + think
        s = self.say(sen)
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, s)
        length = t_rev + 0.15 + dur(s) + 1.4 + self.extra / 2
        e = it.get("emoji")

        def draw(fr, d, tt):
            ok = tt >= t_rev
            if hidden == 1:   # харьцуулах: тэмдгийн оронд асуултын хавтан
                xs = [W / 2 - 260, W / 2, W / 2 + 260]
                for i, tk in enumerate(toks):
                    h = i == 1
                    draw_tile(d, "?" if h and not ok else tk, xs[i], 360, 190, 200, scale=pop(tt, 0.05 + i * 0.08),
                              text_size=130, fill=C_OK if h and ok else (255, 246, 205) if h else C_WHITE,
                              color=(235, 70, 70) if h and not ok else C_INK if h else None)
            else:
                self.expr_tiles(d, toks, 360, tt, [0.05 + i * 0.08 for i in range(len(toks))], size=150,
                                hidden=hidden, ok=ok)
            if e:
                paste_emoji(fr, e, W / 2, 150, 110 * pop(tt, 0.2))
            if ok:
                paste_emoji(fr, "⭐", W / 2 + 330, 230, 90 * pop(tt, t_rev))
            self.countdown(d, tt, t0, count=think)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def term(self, it):
        """"2 + 3" гэдэг нь илэрхийлэл, "= 5" нь түүний утга: хоёуланг нь хаалтаар заана."""
        tl, a, op, b = self.tl, it["a"], it["op"], it["b"]
        c = a + b if op == "+" else a - b
        toks = [str(a), op, str(b), "=", str(c)]
        tl.sound(0.05, SFX_POP)
        s1 = self.say(f"{cap(NOM[a])} {OPS[op]} {NOM[b]}. Ингэж бичсэнийг илэрхийлэл гэнэ.")
        t1 = 0.9
        tl.sound(t1, s1)
        t_br1 = t1 + dur(s1) * 0.5
        tl.sound(t_br1, SFX_POP)
        t2 = t1 + dur(s1) + 0.6
        tl.sound(t2, SFX_POP)
        tl.sound(t2 + 0.25, SFX_POP)
        s2 = self.say(expr_sentence(a, op, b, c))
        tl.sound(t2 + 0.6, s2)
        t3 = t2 + 0.6 + dur(s2) + 0.4
        s3 = self.say(f"{cap(NOM[c])} бол энэ илэрхийллийн утга.")
        tl.sound(t3, SFX_DING)
        tl.sound(t3 + 0.1, s3)
        t = t3 + 0.1 + dur(s3)
        length = t + 1.6 + self.extra
        size, cy = 140, 330
        starts = [0.1, 0.3, 0.5, t2, t2 + 0.25]
        lay = self.expr_layout(toks, size)
        e = it.get("emoji")

        def bracket(d, x0, x1, label_text, col, sc):
            if sc <= 0.02:
                return
            y = cy + size * 0.62 + 18
            d.line([x0, y - 22, x0, y, x1, y, x1, y - 22], fill=col, width=8, joint="curve")
            xm = (x0 + x1) / 2
            d.line([xm, y, xm, y + 22], fill=col, width=8)
            bw = 60 + 30 * len(label_text)
            d.rounded_rectangle([xm - bw / 2 * sc, y + 34, xm + bw / 2 * sc, y + 34 + 76 * sc], int(36 * sc), fill=col)
            draw_text_center(d, label_text, xm, y + 34 + 38 * sc, 48 * sc, C_WHITE)

        def draw(fr, d, tt):
            self.expr_tiles(d, toks, cy, tt, starts, size=size)
            (xa, wa), (xb, wb), (xc, wc) = lay[0], lay[2], lay[4]
            bracket(d, xa - wa / 2, xb + wb / 2, "илэрхийлэл", (33, 140, 230), pop(tt, t_br1))
            bracket(d, xc - wc / 2, xc + wc / 2, "утга", (67, 170, 80), pop(tt, t3))
            if e:
                paste_emoji(fr, e, W / 2, 130, 110 * pop(tt, 0.2))
            draw_your_turn(fr, tt, t3 + 0.1 + dur(s3) + 0.1, length)
        tl.add(length, draw)

    # -- гурван тоотой илэрхийлэл ---------------------------------------
    def twostep(self, it):
        """Дарааллаар бодох: эхний хоёр тооны утгыг гаргаад, гурав дахь тоог нэмж/хасна."""
        tl = self.tl
        nums, ops = parse_chain(it["e"])
        vals = chain_vals(nums, ops)
        r1, c = vals[1], vals[2]
        toks = chain_toks(nums, ops) + ["=", str(c)]
        toks2 = [str(r1), ops[1], str(nums[2]), "=", str(c)]
        tl.sound(0.05, SFX_POP)
        s1 = self.say(cap(chain_read(nums, ops)) + ".")
        t1 = 0.8
        tl.sound(t1, s1)
        t2 = t1 + dur(s1) + 0.5
        s2 = self.say(f"Эхлээд {NOM[nums[0]]} {OPS[ops[0]]} {NOM[nums[1]]}.")
        tl.sound(t2, SFX_POP)
        tl.sound(t2 + 0.15, s2)
        t2b = t2 + 0.15 + dur(s2) + 0.3
        s2b = self.say(f"{cap(NOM[r1])} болно.")
        tl.sound(t2b, SFX_POP)
        tl.sound(t2b + 0.1, s2b)
        t3 = t2b + 0.1 + dur(s2b) + 0.5
        s3 = self.say(f"Одоо {NOM[r1]} {OPS[ops[1]]} {NOM[nums[2]]}.")
        for k in range(3):
            tl.sound(t3 + k * 0.15, SFX_POP)
        tl.sound(t3 + 0.3, s3)
        t3b = t3 + 0.3 + dur(s3) + 0.3
        s3b = self.say(f"{cap(NOM[c])} болно.")
        tl.sound(t3b, SFX_DING)
        tl.sound(t3b + 0.1, s3b)
        t4 = t3b + 0.1 + dur(s3b) + 0.5
        s4 = self.say(chain_sentence(nums, ops))
        tl.sound(t4, SFX_DING)
        tl.sound(t4 + 0.1, s4)
        t = t4 + 0.1 + dur(s4)
        length = t + 1.6 + self.extra
        cy1, sz1, cy2, sz2 = 190, 118, 540, 104
        lay1, lay2 = self.expr_layout(toks, sz1), self.expr_layout(toks2, sz2)
        starts1 = [0.1 + i * 0.12 for i in range(5)] + [0.8, 0.9]
        starts2 = [t3, t3 + 0.15, t3 + 0.3, t3b - 0.1, t3b - 0.1]
        x0, x1 = lay1[0][0] - lay1[0][1] / 2, lay1[2][0] + lay1[2][1] / 2
        xm, yb = (x0 + x1) / 2, cy1 + sz1 * 0.55 + 16
        yc = yb + 95

        def draw(fr, d, tt):
            if tt >= t2:   # эхний хоёр тоог тодруулна
                p = ease_out(clamp((tt - t2) / 0.4))
                d.rounded_rectangle([x0 - 16, cy1 - sz1 * 0.62, x0 - 16 + (x1 - x0 + 32) * p, cy1 + sz1 * 0.62],
                                    30, fill=(255, 236, 170))
            self.expr_tiles(d, toks, cy1, tt, starts1, size=sz1, hidden=6, ok=tt >= t4)
            if tt >= t2:   # хаалт
                col = (33, 140, 230)
                d.line([x0, yb - 18, x0, yb, x1, yb, x1, yb - 18], fill=col, width=8, joint="curve")
                d.line([xm, yb, xm, yc - 50], fill=col, width=8)
            sc = pop(tt, t2b)
            if sc > 0.02:
                r = 50 * sc
                d.ellipse([xm - r, yc - r, xm + r, yc + r], fill=C_HL, outline=(33, 140, 230), width=6)
                draw_word(d, str(r1), xm, yc, 60 * sc, ref="0")
            if tt >= t3:   # дунд утгаас доод мөр рүү сум
                xe, ye = lay2[0][0], cy2 - sz2 * 0.62 - 12
                p = ease_out(clamp((tt - t3) / 0.5))
                xs, ys = xm, yc + 54
                xp, yp = xs + (xe - xs) * p, ys + (ye - ys) * p
                d.line([xs, ys, xp, yp], fill=(255, 138, 60), width=7)
                if p > 0.9:
                    d.polygon([(xe, ye + 6), (xe - 16, ye - 20), (xe + 16, ye - 20)], fill=(255, 138, 60))
                self.expr_tiles(d, toks2, cy2, tt, starts2, size=sz2, hidden=4, ok=tt >= t3b)
            draw_your_turn(fr, tt, t, length)
        tl.add(length, draw)

    def chain(self, it):
        """Зургаар: эхлээд a зүйл, дараа нь нэмэгдэж эсвэл явж, эцэст нь үлдсэнийг тоолно."""
        tl = self.tl
        nums, ops = parse_chain(it["e"])
        vals = chain_vals(nums, ops)
        c = vals[-1]
        e, obj = it.get("emoji", "🍎"), it.get("obj", "")
        says = it.get("says") or []
        mxv = max(vals)
        size = 92 if mxv <= 5 else 78
        pos = obj_grid(mxv, W / 2, 270, size, gap=0.45)
        texts = [f"{cap(ATTR[nums[0]])} {obj} байна."]
        for o, n in zip(ops, nums[1:]):
            texts.append(f"Дахиад {ATTR[n]} {obj} нэмэгдлээ." if o == "+" else f"Үүнээс {ACC[n]} нь авъя.")
        texts = [says[j] if j < len(says) and says[j] else txt for j, txt in enumerate(texts)]
        tl.sound(0.05, SFX_POP)
        t, st = 0.5, []
        for j, txt in enumerate(texts):
            s = self.say(txt)
            if j:
                tl.sound(t, SFX_WHOOSH)
            st.append(t + (0.3 if j else 0))
            tl.sound(st[-1], s)
            t = st[-1] + dur(s) + 0.4
        events = [[] for _ in pos]   # зүйл бүрийн (мөч, "in"/"out", эрэмбэ)
        for j in range(1, len(vals)):
            v0, v1 = vals[j - 1], vals[j]
            for i in (range(v0, v1) if v1 > v0 else range(v1, v0)):
                events[i].append((st[j], "in" if v1 > v0 else "out", abs(i - v0)))
        q = self.say("Одоо хэд болов? Тоолъё." if c else "Хэд үлдэв? Юу ч үлдсэнгүй.")
        tl.sound(t, q)
        t += dur(q) + 0.3
        steps = []
        for i in range(c):
            cl = self.num(i + 1)
            tl.sound(t, SFX_TICK)
            tl.sound(t + 0.05, cl)
            steps.append(t)
            t += 0.05 + dur(cl) + 0.22
        t_eq = t + 0.3
        tl.sound(t_eq, SFX_POP)
        tl.sound(t_eq + 0.25, SFX_POP)
        sen = self.say(chain_sentence(nums, ops))
        tl.sound(t_eq + 0.6, sen)
        t = t_eq + 0.6 + dur(sen)
        length = t + 1.7 + self.extra
        toks = chain_toks(nums, ops) + ["=", str(c)]
        starts = [st[0]]
        for j in range(1, len(vals)):
            starts += [st[j], st[j] + 0.15]
        starts += [t_eq, t_eq + 0.25]

        def draw(fr, d, tt):
            for i, (x, y) in enumerate(pos):
                ev = [ev for ev in events[i] if tt >= ev[0]]
                xx = x
                if not ev:
                    if i >= nums[0]:
                        continue
                    sc = size * pop(tt, st[0] - 0.3 + i * 0.05)
                elif ev[-1][1] == "out":
                    t0, _, k = ev[-1]
                    p = ease_in_out(clamp((tt - t0 - k * 0.08) / 0.9))
                    r = size * 0.5
                    d.ellipse([x - r, y - r, x + r, y + r], outline=C_GHOST, width=5)
                    if p < 1:
                        paste_emoji(fr, e, x + 700 * p ** 2, y - 260 * p, size * (1 - 0.3 * p))
                    continue
                else:
                    t0, _, k = ev[-1]
                    p = ease_out(clamp((tt - t0 - k * 0.08) / 0.7))
                    xx, sc = x + (W - x + 100) * (1 - p), size
                on = i < len(steps) and tt >= steps[i]
                if on:
                    d.ellipse([xx - size * 0.6, y - size * 0.6, xx + size * 0.6, y + size * 0.6], fill=(255, 245, 205))
                paste_emoji(fr, e, xx, y, sc)
                if on:
                    label(d, str(i + 1), xx, y - size * 0.7, 26)
            self.expr_tiles(d, toks, 590, tt, starts, size=104)
            draw_your_turn(fr, tt, t + 0.1, length)
        tl.add(length, draw)

    def jumps(self, it, idx, total):
        """Тоон хэрчмээр гурван тоотой илэрхийлэл: эхлээд нэг зүг, дараа нь дахин үсэрнэ."""
        tl, st, ks, mx = self.tl, it["start"], it["steps"], it.get("max", 10)
        nums, ops = [st] + [abs(k) for k in ks], ["+" if k > 0 else "−" for k in ks]
        vals = chain_vals(nums, ops)
        c = vals[-1]
        q = self.say(f"{cap(chain_read(nums, ops))} хэд вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for j in range(3):
            tl.sound(t0 + j, SFX_TICK)
        t = t0 + 3
        path, hops, seg, seg_t = [st], [], [], []
        for j, k in enumerate(ks):
            s = self.say(f"{cap(ABL[vals[j]])} {'баруун' if k > 0 else 'зүүн'} тийш {ATTR[abs(k)]} удаа үсэрье.")
            seg_t.append(t)
            tl.sound(t, s)
            t += dur(s) + 0.2
            sg = 1 if k > 0 else -1
            for _ in range(abs(k)):
                path.append(path[-1] + sg)
                tl.sound(t, SFX_POP)
                hops.append(t)
                seg.append(j)
                t += 0.6
            t += 0.3
        t_rev = t
        a = self.say(chain_sentence(nums, ops))
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2
        toks = chain_toks(nums, ops) + ["=", str(c)]
        lay = self.expr_layout(toks, 96)
        cols = [(255, 138, 60), (150, 60, 180)]

        def draw(fr, d, tt):
            ok = tt >= t_rev
            done = sum(1 for h in hops if tt >= h + 0.35)
            self.draw_line(d, mx, lambda v: True, hl=c if ok else path[done],
                           hl_fill=C_OK if ok else C_HL)
            for i, h in enumerate(hops):   # шат бүр өөр өнгөөр
                if tt >= h + 0.3:
                    x0, x1 = sorted((self.line_x(path[i], mx), self.line_x(path[i + 1], mx)))
                    d.arc([x0, self.LINE_Y - 62, x1, self.LINE_Y + 18], 180, 360, fill=cols[seg[i] % 2], width=6)
            for j, ts in enumerate(seg_t):   # илэрхийллийн аль хэсгийг бодож байгааг доогуур нь зурна
                if tt >= ts:
                    (xa, wa), (xb, wb) = lay[2 * j + 1], lay[2 * j + 2]
                    p = ease_out(clamp((tt - ts) / 0.4))
                    xl, xr = xa - wa / 2, xb + wb / 2
                    d.rounded_rectangle([xl, 140 + 62, xl + (xr - xl) * p, 140 + 74], 6, fill=cols[j % 2])
            self.expr_tiles(d, toks, 140, tt, [0.1 + i * 0.08 for i in range(len(toks))], size=96,
                            hidden=len(toks) - 1, ok=ok)
            x, y = self.hop_xy(tt, path, hops, mx, 100)
            paste_emoji(fr, it["emoji"], x, y, 100 * pop(tt, 0.1))
            if ok:
                paste_emoji(fr, "⭐", x + 60, y - 60, 70 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    # -- нуугдсан тоо ---------------------------------------------------
    def fill(self, it):
        """Зургаар нуугдсан тоог олно. "+": a зүйл ба хоосон нүднүүд, a-аас цааш тоолж c болгоно.
        "−": a зүйлээс c үлдтэл нэг нэгээр нь авч тоолно. Илэрхийлэл "a op ? = c"."""
        tl, a, c = self.tl, it["a"], it["c"]
        add = it.get("op", "+") == "+"
        k = c - a if add else a - c
        e, obj = it.get("emoji", "🍎"), it.get("obj", "")
        says = it.get("says") or []
        n = max(a, c)
        size = 92 if n <= 5 else 78
        pos = obj_grid(n, W / 2, 270, size, gap=0.45)
        toks = [str(a), "+" if add else "−", str(k), "=", str(c)]
        texts = ([f"{cap(ATTR[a])} {obj} байна. {cap(NOM[c])} болгоё.", f"Хэдийг нэмэх вэ? {cap(ABL[a])} цааш тоолъё.",
                  f"{cap(ATTR[k])} {obj} нэмэгдлээ."] if add else
                 [f"{cap(ATTR[a])} {obj} байна. {cap(ACC[c])} нь үлдээе.", "Хэдийг нь авах вэ? Тоолж авъя.",
                  f"{cap(ATTR[k])} {obj} авлаа."])
        texts = [says[j] if j < len(says) and says[j] else txt for j, txt in enumerate(texts)]
        tl.sound(0.05, SFX_POP)
        s1 = self.say(texts[0])
        t1 = 0.5
        tl.sound(t1, s1)
        t_ex = t1 + dur(s1) + 0.2
        starts = [t_ex + i * 0.12 for i in range(5)]
        for st in starts:
            tl.sound(st, SFX_POP)
        s2 = self.say(texts[1])
        t2 = t_ex + 0.9
        tl.sound(t2, s2)
        t = t2 + dur(s2) + 0.4
        steps = []
        for j in range(k):
            cl = self.num(a + 1 + j if add else j + 1)
            tl.sound(t, SFX_POP if add else SFX_WHOOSH)
            tl.sound(t + 0.1, cl)
            steps.append(t)
            t += 0.1 + dur(cl) + 0.3
        t3 = t + 0.2
        s3 = self.say(texts[2])
        tl.sound(t3, SFX_DING)
        tl.sound(t3 + 0.1, s3)
        t4 = t3 + 0.1 + dur(s3) + 0.3
        sen = self.say(expr_sentence(a, "+" if add else "−", k, c))
        tl.sound(t4, sen)
        t = t4 + dur(sen)
        length = t + 1.7 + self.extra

        def draw(fr, d, tt):
            for i, (x, y) in enumerate(pos):
                if add:
                    if i < a:
                        paste_emoji(fr, e, x, y, size * pop(tt, t1 - 0.3 + i * 0.05))
                        continue
                    j = i - a
                    r = size * 0.55
                    if tt < steps[j]:   # хоосон нүд
                        sc = pop(tt, t1 + 0.2 + j * 0.05)
                        if sc > 0.02:
                            d.ellipse([x - r * sc, y - r * sc, x + r * sc, y + r * sc], outline=C_GHOST, width=6)
                        continue
                    d.ellipse([x - size * 0.6, y - size * 0.6, x + size * 0.6, y + size * 0.6], fill=(220, 245, 215))
                    paste_emoji(fr, e, x, y, size * pop(tt, steps[j]))
                    label(d, str(a + 1 + j), x, y - size * 0.72, 28)
                else:
                    j = a - 1 - i   # төгсгөлөөс нь авна
                    if i < c or tt < steps[j]:
                        paste_emoji(fr, e, x, y, size * pop(tt, t1 - 0.3 + i * 0.05))
                        continue
                    p = ease_in_out(clamp((tt - steps[j]) / 0.9))
                    r = size * 0.5
                    d.ellipse([x - r, y - r, x + r, y + r], outline=C_GHOST, width=5)
                    if p < 1:
                        paste_emoji(fr, e, x + 700 * p ** 2, y - 260 * p, size * (1 - 0.3 * p))
                    label(d, str(j + 1), x, y, 30)
            if tt >= t_ex:
                self.expr_tiles(d, toks, 590, tt, starts, size=104, hidden=2, ok=tt >= t3)
            if tt >= t3:
                paste_emoji(fr, "⭐", self.expr_layout(toks, 104)[2][0] + 60, 530, 64 * pop(tt, t3))
            draw_your_turn(fr, tt, t + 0.1, length)
        tl.add(length, draw)

    def hopto(self, it, idx, total):
        """Тоон хэрчим: start-аас end хүртэл хэдэн удаа үсрэх вэ? Үсрэлтийг тоолно."""
        tl, st, en, mx = self.tl, it["start"], it["end"], it.get("max", 10)
        k, add = abs(en - st), en > st
        op = "+" if add else "−"
        toks = [str(st), op, str(k), "=", str(en)]
        q = self.say(f"{cap(ABL[st])} {NOM[en]} хүртэл хэдэн удаа үсрэх вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for j in range(3):
            tl.sound(t0 + j, SFX_TICK)
        t = t0 + 3.2
        path, hops = [st], []
        for j in range(k):
            path.append(path[-1] + (1 if add else -1))
            cl = self.num(j + 1)
            tl.sound(t, SFX_POP)
            tl.sound(t + 0.15, cl)
            hops.append(t)
            t += max(0.7, 0.15 + dur(cl) + 0.2)
        t_rev = t + 0.2
        s = self.say(f"{cap(ATTR[k])} удаа үсэрлээ.")
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.1, s)
        t4 = t_rev + 0.1 + dur(s) + 0.3
        sen = self.say(expr_sentence(st, op, k, en))
        tl.sound(t4, sen)
        length = t4 + dur(sen) + 1.4 + self.extra / 2

        def draw(fr, d, tt):
            ok = tt >= t_rev
            done = sum(1 for h in hops if tt >= h + 0.35)
            self.draw_line(d, mx, lambda v: True, hl=en, hl_fill=C_OK if done == k else (255, 214, 80))
            for i, h in enumerate(hops):
                if tt >= h + 0.3:
                    x0, x1 = sorted((self.line_x(path[i], mx), self.line_x(path[i + 1], mx)))
                    d.arc([x0, self.LINE_Y - 62, x1, self.LINE_Y + 18], 180, 360, fill=(255, 138, 60), width=6)
                    sc = pop(tt, h + 0.3)
                    r = 26 * sc
                    xm, ym = (x0 + x1) / 2, self.LINE_Y - 170
                    d.ellipse([xm - r, ym - r, xm + r, ym + r], fill=(255, 138, 60))
                    draw_text_center(d, str(i + 1), xm, ym, 34 * sc, C_WHITE)
            self.expr_tiles(d, toks, 140, tt, [0.1 + i * 0.08 for i in range(5)], size=96, hidden=2, ok=ok)
            x, y = self.hop_xy(tt, path, hops, mx, 100)
            paste_emoji(fr, it["emoji"], x, y, 100 * pop(tt, 0.1))
            if ok:   # одыг хариу тоон дээр: үсрэлтийн тоог дарахгүй
                paste_emoji(fr, "⭐", self.line_x(en, mx) + 42, self.LINE_Y + 40, 56 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    # -- дэс дугаар -----------------------------------------------------
    def tenfill(self, it):
        """Аравт шилжиж нэмэх: эхлээд a-г арав болгоно (10 − a-г аравтын хүрээнд зөөнө), дараа нь үлдсэнийг нэмнэ.
        8 + 5: 8 дээр 2 нэмбэл арав, 3 үлдэнэ, арав нэмэх гурав тэнцүү арван гурав."""
        tl, a, b = self.tl, it["a"], it["b"]
        e, obj = it.get("emoji", "🍎"), it.get("obj", "")
        r, c = 10 - a, a + b
        k = b - r
        cell, size = 92, 70
        fx, fy = 400, 250                                    # аравтын хүрээний төв
        x0, y0, x1, y1 = fx - 2.5 * cell, fy - cell, fx + 2.5 * cell, fy + cell
        slots = [(x0 + cell * (j % 5 + 0.5), y0 + cell * (j // 5 + 0.5)) for j in range(10)]
        right = obj_grid(b, 960, fy, size, gap=0.45)
        toks = [str(a), "+", str(b), "=", str(c)]
        lay = self.expr_layout(toks, 96)
        ey = 520
        tl.sound(0.05, SFX_POP)
        s1 = self.say(it.get("say1") or f"{cap(ATTR[a])} {obj} байна. Дахиад {ATTR[b]} {obj} нэмье.")
        t1 = 0.5
        tl.sound(t1, s1)
        t_b = t1 + dur(s1) * 0.55
        t_ex = t1 + dur(s1) + 0.2
        starts = [t_ex + i * 0.12 for i in range(5)]
        for st in starts:
            tl.sound(st, SFX_POP)
        s2 = self.say(f"Эхлээд арав болгоё. {cap(NOM[a])} дээр {NOM[r]} нэмбэл арав.")
        t2 = t_ex + 0.9
        tl.sound(t2, s2)
        t = t2 + dur(s2) + 0.3
        moves = []
        for j in range(r):
            cl = self.num(a + 1 + j)
            tl.sound(t, SFX_WHOOSH)
            tl.sound(t + 0.35, cl)
            moves.append(t)
            t += 0.35 + dur(cl) + 0.3
        t_full = moves[-1] + 0.5
        t3 = t + 0.1
        s3 = self.say(f"{cap(ATTR[k])} {obj} үлдлээ. Арав нэмэх {NOM[k]} тэнцүү {NOM[c]}.")
        tl.sound(t3, SFX_POP)
        tl.sound(t3 + 0.2, s3)
        t4 = t3 + 0.2 + dur(s3) + 0.2
        sen = self.say(expr_sentence(a, "+", b, c))
        tl.sound(t4, SFX_DING)
        tl.sound(t4 + 0.15, sen)
        t = t4 + 0.15 + dur(sen)
        length = t + 1.7 + self.extra

        def draw(fr, d, tt):
            sf = pop(tt, 0.05, 0.5)
            if sf > 0.05:   # аравтын хүрээ: 2 эгнээ, 5 нүд
                d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 18, fill=C_WHITE,
                                    outline=C_OK if tt >= t_full else (255, 138, 60), width=6)
                for j in range(1, 5):
                    d.line([x0 + j * cell, y0, x0 + j * cell, y1], fill=(235, 214, 190), width=3)
                d.line([x0, fy, x1, fy], fill=(235, 214, 190), width=3)
            for j, (x, y) in enumerate(slots[:a]):
                paste_emoji(fr, e, x, y, size * pop(tt, t1 - 0.3 + j * 0.05))
            if tt >= t_b:
                draw_text_center(d, "+", 692, fy, 90 * pop(tt, t_b), C_INK)
            for j, (x, y) in enumerate(right):
                if j < r and tt >= moves[j]:   # аравтын хүрээ рүү үсэрнэ
                    p = ease_in_out(clamp((tt - moves[j]) / 0.5))
                    tx, ty = slots[a + j]
                    xx, yy = x + (tx - x) * p, y + (ty - y) * p - 70 * math.sin(p * math.pi)
                    paste_emoji(fr, e, xx, yy, size)
                    if p >= 1:
                        label(d, str(a + 1 + j), tx + size * 0.42, ty - size * 0.42, 22)
                    continue
                if j >= r and tt >= t3:   # үлдсэн нь
                    d.ellipse([x - size * 0.62, y - size * 0.62, x + size * 0.62, y + size * 0.62], fill=(220, 245, 215))
                paste_emoji(fr, e, x, y, size * pop(tt, t_b + j * 0.06))
            if tt >= t_full:
                draw_tile(d, "10", fx, y1 + 58, 96, 72, scale=pop(tt, t_full), text_size=50, fill=C_OK)
            if tt >= t3:
                ys = [y for _, y in right[r:]]
                draw_tile(d, str(k), (min(x for x, _ in right[r:]) + max(x for x, _ in right[r:])) / 2,
                          max(ys) + size * 1.0, 72, 64, scale=pop(tt, t3), text_size=44, fill=(220, 245, 215))
            if tt >= t_ex:
                self.expr_tiles(d, toks, ey, tt, starts, size=96, hidden=4, ok=tt >= t4)
            bx = lay[2][0]   # b-г r ба k болгож задлана
            for dx, v, t0 in ((-58, r, t2 + 0.3), (58, k, t3)):
                if tt >= t0:
                    s = pop(tt, t0)
                    d.line([bx, ey + 54, bx + dx * s, 618], fill=(150, 160, 185), width=4)
                    draw_tile(d, str(v), bx + dx, 652, 62, 56, scale=s, text_size=38, fill=(255, 246, 205))
            if tt >= t4:
                paste_emoji(fr, "⭐", lay[4][0] + 62, ey - 58, 64 * pop(tt, t4))
            draw_your_turn(fr, tt, t + 0.1, length)
        tl.add(length, draw)

    def tentake(self, it):
        """Аравт шилжиж хасах: эхлээд a-аас нэгжийг нь хасаж арав болгоно, дараа нь үлдсэнийг аравтын хүрээнээс хасна.
        13 − 5: арван гурваас гурвыг хасвал арав, дахиад хоёрыг хасна, арваас хоёрыг хасвал найм."""
        tl, a, b = self.tl, it["a"], it["b"]
        e, obj = it.get("emoji", "🍎"), it.get("obj", "")
        k, c = a - 10, a - b          # k: аравтын хүрээнээс гадуурх нэгж
        r = b - k                     # аравтын хүрээнээс хасах
        cell, size = 92, 70
        fx, fy = 400, 250
        x0, y0, x1, y1 = fx - 2.5 * cell, fy - cell, fx + 2.5 * cell, fy + cell
        slots = [(x0 + cell * (j % 5 + 0.5), y0 + cell * (j // 5 + 0.5)) for j in range(10)]
        right = obj_grid(k, 960, fy, size, gap=0.45)
        toks = [str(a), "−", str(b), "=", str(c)]
        lay = self.expr_layout(toks, 96)
        ey = 520
        tl.sound(0.05, SFX_POP)
        s1 = self.say(it.get("say1") or f"{cap(ATTR[a])} {obj} байна. {cap(ACC[b])} хасъя.")
        t1 = 0.5
        tl.sound(t1, s1)
        t_ex = t1 + dur(s1) + 0.2
        starts = [t_ex + i * 0.12 for i in range(5)]
        for st in starts:
            tl.sound(st, SFX_POP)
        s2 = self.say(f"Эхлээд арав хүртэл хасъя. {cap(ABL[a])} {ACC[k]} хасвал арав.")
        t2 = t_ex + 0.9
        tl.sound(t2, s2)
        t = t2 + dur(s2) + 0.3
        gone_r = {}                   # баруун талын нэгж явах мөч
        for j in range(k):
            cl = self.num(a - 1 - j)
            tl.sound(t, SFX_WHOOSH)
            tl.sound(t + 0.35, cl)
            gone_r[k - 1 - j] = (t, a - 1 - j)
            t += 0.35 + dur(cl) + 0.3
        t_ten = t
        s3 = self.say(f"Дахиад {ACC[r]} хасна. Арваас {ACC[r]} хасвал {NOM[c]}.")
        t3 = t + 0.1
        tl.sound(t3, SFX_POP)
        tl.sound(t3 + 0.2, s3)
        t = t3 + 0.2 + dur(s3) + 0.3
        gone_f = {}                   # аравтын хүрээнээс явах мөч
        for j in range(r):
            cl = self.num(9 - j)
            tl.sound(t, SFX_WHOOSH)
            tl.sound(t + 0.35, cl)
            gone_f[9 - j] = (t, 9 - j)
            t += 0.35 + dur(cl) + 0.3
        t4 = t + 0.1
        sen = self.say(expr_sentence(a, "−", b, c))
        tl.sound(t4, SFX_DING)
        tl.sound(t4 + 0.15, sen)
        t = t4 + 0.15 + dur(sen)
        length = t + 1.7 + self.extra

        def leaving(fr, d, x, y, lt, n):
            p = ease_in_out(clamp((tt_[0] - lt) / 0.9))
            rr = size * 0.5
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=C_GHOST, width=5)
            label(d, str(n), x, y - size * 0.62, 22)
            if p < 1:
                paste_emoji(fr, e, x + 600 * p ** 2, y - 240 * p, size * (1 - 0.3 * p))

        tt_ = [0.0]

        def draw(fr, d, tt):
            tt_[0] = tt
            sf = pop(tt, 0.05, 0.5)
            if sf > 0.05:
                d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 18, fill=C_WHITE,
                                    outline=C_OK if t_ten <= tt < t3 + 0.2 + dur(s3) else (255, 138, 60), width=6)
                for j in range(1, 5):
                    d.line([x0 + j * cell, y0, x0 + j * cell, y1], fill=(235, 214, 190), width=3)
                d.line([x0, fy, x1, fy], fill=(235, 214, 190), width=3)
            for j, (x, y) in enumerate(slots):
                if j in gone_f and tt >= gone_f[j][0]:
                    leaving(fr, d, x, y, *gone_f[j])
                    continue
                if tt >= t4 and j < c:
                    d.ellipse([x - size * 0.6, y - size * 0.6, x + size * 0.6, y + size * 0.6], fill=(220, 245, 215))
                paste_emoji(fr, e, x, y, size * pop(tt, t1 - 0.3 + j * 0.05))
            for j, (x, y) in enumerate(right):
                if j in gone_r and tt >= gone_r[j][0]:
                    leaving(fr, d, x, y, *gone_r[j])
                    continue
                paste_emoji(fr, e, x, y, size * pop(tt, t1 + 0.3 + j * 0.06))
            if tt >= t_ten:
                draw_tile(d, "10", fx, y1 + 58, 96, 72, scale=pop(tt, t_ten), text_size=50, fill=C_OK)
            if tt >= t_ex:
                self.expr_tiles(d, toks, ey, tt, starts, size=96, hidden=4, ok=tt >= t4)
            bx = lay[2][0]   # b-г k ба r болгож задлана
            for dx, v, t0 in ((-58, k, t2 + 0.3), (58, r, t3)):
                if tt >= t0:
                    s = pop(tt, t0)
                    d.line([bx, ey + 54, bx + dx * s, 618], fill=(150, 160, 185), width=4)
                    draw_tile(d, str(v), bx + dx, 652, 62, 56, scale=s, text_size=38, fill=(255, 246, 205))
            if tt >= t4:
                paste_emoji(fr, "⭐", lay[4][0] + 62, ey - 58, 64 * pop(tt, t4))
            draw_your_turn(fr, tt, t + 0.1, length)
        tl.add(length, draw)

    def ordn(self, n):
        return self.read(cap(ORD[n]) + ".")

    def _row(self, d, fr, tt, row, xs, cy, size, appear=0.05, ring=None, bounce=None, dim=None):
        for i, e in enumerate(row):
            x = xs[i]
            sc = pop(tt, appear + i * 0.05)
            if ring is not None and i == ring:
                d.ellipse([x - size * 0.66, cy - size * 0.66, x + size * 0.66, cy + size * 0.66], fill=(255, 241, 190))
                ring_r = size * 0.66
                d.ellipse([x - ring_r, cy - ring_r, x + ring_r, cy + ring_r], outline=(235, 70, 70), width=6)
            b = 1.0
            if bounce is not None and i == bounce:
                b = 1 + 0.06 * math.sin(2 * math.pi * 1.6 * tt)
            paste_emoji(fr, e, x, cy, size * sc * b)

    def ordinal(self, it):
        tl, row = self.tl, it["row"]
        k = len(row)
        xs, cy, size = row_layout(k)
        tl.sound(0.05, SFX_POP)
        t = 0.9 + k * 0.05
        steps = []
        for i in range(k):
            a = self.ordn(i + 1)
            tl.sound(t, SFX_TICK)
            tl.sound(t + 0.05, a)
            steps.append(t)
            t += 0.05 + dur(a) + 0.3
        if it.get("say"):
            t += 0.3
            s = self.say(it["say"])
            tl.sound(t, s)
            t += dur(s)
        length = t + 1.6 + self.extra
        ly = cy + size * 0.95

        def draw(fr, d, tt):
            cur = next((i for i in range(k) if steps[i] <= tt < (steps[i + 1] if i + 1 < k else steps[i] + 1.0)), None)
            self._row(d, fr, tt, row, xs, cy, size, ring=cur)
            for i in range(k):
                if tt >= steps[i]:
                    ord_label(d, i + 1, xs[i], ly, 30 if k <= 7 else 24, pop(tt, steps[i], 0.3),
                              fill=C_HL if i == cur else C_WHITE)
            # тоолох чиглэл: зүүнээс баруун тийш
            ax0, ax1, ay = xs[0] - size * 0.4, xs[-1] + size * 0.4, cy - size * 0.95
            pa = clamp((tt - 0.4) / 0.6)
            if pa > 0:
                xe = ax0 + (ax1 - ax0) * ease_out(pa)
                d.line([ax0, ay, xe, ay], fill=(150, 160, 185), width=6)
                d.polygon([(xe + 16, ay), (xe - 6, ay - 13), (xe - 6, ay + 13)], fill=(150, 160, 185))
            draw_your_turn(fr, tt, steps[-1] + 0.6, length)
        tl.add(length, draw)

    def _reveal_count(self, t, n, from_right=False):
        """Хариу харуулахад 1..n хүртэл хурдан дугаарлана (дуугүй, жижиг тиктэй)."""
        steps = []
        for i in range(n):
            self.tl.sound(t, SFX_TICK)
            steps.append(t)
            t += 0.22
        return steps, t

    def which(self, it, idx, total):
        tl, row, tgt = self.tl, it["row"], it["target"]
        k, n = len(row), it["target"] + 1
        xs, cy, size = row_layout(k, 300)
        names = it.get("names")
        q = self.say(it.get("ask") or (f"{cap(names[tgt])} хэд дэх вэ?" if names else "Энэ хэд дэх вэ?"))
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for j in range(3):
            tl.sound(t0 + j, SFX_TICK)
        steps, t = self._reveal_count(t0 + 3, n)
        t_rev = t + 0.05
        a = self.say(it.get("answer") or (f"{cap(names[tgt])} {ORDT[n]} байна." if names else cap(ORD[n]) + "."))
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2
        ly = cy + size * 0.95

        def draw(fr, d, tt):
            ok = tt >= t_rev
            self._row(d, fr, tt, row, xs, cy, size, ring=tgt, bounce=None if ok else tgt)
            for i, st in enumerate(steps):
                if tt >= st:
                    ord_label(d, i + 1, xs[i], ly, 28 if k <= 7 else 22, pop(tt, st, 0.25),
                              fill=C_OK if (i == tgt and ok) else C_WHITE)
            draw_tile(d, f"{n}-р" if ok else "?", W / 2, 570, 190, 120, scale=pop(tt, 0.3), text_size=78,
                      fill=C_OK if ok else C_WHITE, color=None if ok else (235, 70, 70))
            if ok:
                paste_emoji(fr, "⭐", W / 2 + 110, 515, 76 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def find(self, it, idx, total):
        tl, row, n = self.tl, it["row"], it["n"]
        k = len(row)
        right = it.get("from") == "right"
        tgt = k - n if right else n - 1
        xs, cy, size = row_layout(k, 330)
        q = self.say(it.get("ask") or f"{cap(ORD[n])} нь аль нь вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for j in range(3):
            tl.sound(t0 + j, SFX_TICK)
        steps, t = self._reveal_count(t0 + 3, n)
        t_rev = t + 0.05
        a = self.say(it.get("answer") or f"Энэ бол {ORD[n]}.")
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2
        ly = cy + size * 0.95
        order = list(range(k - 1, -1, -1)) if right else list(range(k))

        def draw(fr, d, tt):
            ok = tt >= t_rev
            self._row(d, fr, tt, row, xs, cy, size, ring=tgt if ok else None)
            for j, st in enumerate(steps):
                if tt >= st:
                    i = order[j]
                    ord_label(d, j + 1, xs[i], ly, 28 if k <= 7 else 22, pop(tt, st, 0.25),
                              fill=C_OK if (i == tgt and ok) else C_WHITE)
            tag = "⬅️ Баруун талаас" if right else "➡️ Зүүн талаас"
            draw_text_center(d, f"{n}-р", W / 2, 150, 70 * pop(tt, 0.2), (235, 70, 70))
            draw_text_center(d, tag[2:].strip(), W / 2, 215, 34 * pop(tt, 0.3), C_INK)
            if ok:
                paste_emoji(fr, "⭐", xs[tgt] + size * 0.5, cy - size * 0.6, 64 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def sides(self, it):
        tl, row, tgt, names = self.tl, it["row"], it["target"], it["names"]
        k = len(row)
        nl, nr = tgt + 1, k - tgt
        xs, cy, size = row_layout(k, 330)
        tl.sound(0.05, SFX_POP)
        t = 0.8
        h1 = self.say("Зүүн талаас тоолъё.")
        tl.sound(t, h1)
        t += dur(h1) + 0.3
        left = []
        for i in range(nl):
            a = self.ordn(i + 1)
            tl.sound(t, SFX_TICK)
            tl.sound(t + 0.05, a)
            left.append(t)
            t += 0.05 + dur(a) + 0.25
        s1 = self.say(f"{cap(names[tgt])} зүүн талаас {ORDT[nl]} байна.")
        t_l = t + 0.1
        tl.sound(t_l, SFX_DING)
        tl.sound(t_l + 0.1, s1)
        t = t_l + 0.1 + dur(s1) + 0.6
        t_switch = t
        h2 = self.say("Одоо баруун талаас тоолъё.")
        tl.sound(t, SFX_WHOOSH)
        tl.sound(t + 0.2, h2)
        t += 0.2 + dur(h2) + 0.3
        rightst = []
        for i in range(nr):
            a = self.ordn(i + 1)
            tl.sound(t, SFX_TICK)
            tl.sound(t + 0.05, a)
            rightst.append(t)
            t += 0.05 + dur(a) + 0.25
        s2 = self.say(f"Баруун талаас {ORDT[nr]} байна.")
        t_r = t + 0.1
        tl.sound(t_r, SFX_DING)
        tl.sound(t_r + 0.1, s2)
        t = t_r + 0.1 + dur(s2)
        length = t + 1.8 + self.extra
        ly = cy + size * 0.95

        def draw(fr, d, tt):
            self._row(d, fr, tt, row, xs, cy, size, ring=tgt)
            phase_r = tt >= t_switch
            if not phase_r:
                for j, st in enumerate(left):
                    if tt >= st:
                        ord_label(d, j + 1, xs[j], ly, 28, pop(tt, st, 0.25),
                                  fill=C_OK if (j == tgt and tt >= t_l) else C_WHITE)
                draw_text_center(d, "Зүүн талаас", W / 2, 165, 46 * pop(tt, 0.6), (33, 140, 230))
                paste_emoji(fr, "➡️", W / 2 - 230, 165, 60 * pop(tt, 0.7))
            else:
                for j, st in enumerate(rightst):
                    if tt >= st:
                        i = k - 1 - j
                        ord_label(d, j + 1, xs[i], ly, 28, pop(tt, st, 0.25),
                                  fill=C_OK if (i == tgt and tt >= t_r) else (255, 236, 214))
                draw_text_center(d, "Баруун талаас", W / 2, 165, 46 * pop(tt, t_switch), (236, 104, 24))
                paste_emoji(fr, "⬅️", W / 2 + 250, 165, 60 * pop(tt, t_switch + 0.1))
            # дүн: доор хоёр хавтан
            if tt >= t_l:
                draw_text_center(d, "зүүн", W / 2 - 200, 545, 34 * pop(tt, t_l), C_INK)
                draw_tile(d, f"{nl}-р", W / 2 - 200, 610, 150, 90, scale=pop(tt, t_l), text_size=60, fill=C_OK)
            if tt >= t_r:
                draw_text_center(d, "баруун", W / 2 + 200, 545, 34 * pop(tt, t_r), C_INK)
                draw_tile(d, f"{nr}-р", W / 2 + 200, 610, 150, 90, scale=pop(tt, t_r), text_size=60, fill=C_OK)
            draw_your_turn(fr, tt, t_r + 0.2 + dur(s2), length)
        tl.add(length, draw)

    # -- тоон хэрчим ----------------------------------------------------
    LINE_Y = 430

    def line_x(self, v, mx):
        return 110 + v * (W - 220) / mx

    def draw_line(self, d, mx, shown, grow=1.0, hl=None, hl_fill=C_HL, q=None):
        """0-ээс mx хүртэлх хэрчим. shown(v): тоог нь бичих эсэх; q: "?" тавих тоо."""
        y, x0, x1 = self.LINE_Y, self.line_x(0, mx), self.line_x(mx, mx)
        xe = x0 + (x1 - x0) * grow
        d.line([x0, y, xe, y], fill=(90, 110, 160), width=9)
        big = mx > 10   # 20 хүртэлх хэрчим: тоо жижиг, давхцахгүй
        tw, fs = (52, 34) if big else (78, 50)
        for v in range(mx + 1):
            x = self.line_x(v, mx)
            if x > xe + 1:
                break
            d.line([x, y - 20, x, y + 20], fill=(90, 110, 160), width=7)
            if q == v:
                draw_tile(d, "?", x, y + 78, tw, 82, text_size=fs + 2, fill=(255, 246, 205), color=(235, 70, 70))
            elif shown(v):
                if hl == v:
                    draw_tile(d, str(v), x, y + 78, tw, 82, text_size=fs, fill=hl_fill)
                else:
                    draw_word(d, str(v), x, y + 78, fs, ref="0")

    def hop_xy(self, tt, path, times, mx, size):
        """Үсрэгчийн байрлал: path - очих тоонууд, times - path[1:]-ийн үсрэлт эхлэх мөч."""
        base = self.LINE_Y - 24 - size / 2
        i = sum(1 for t0 in times if tt >= t0)
        if not i:
            return self.line_x(path[0], mx), base
        p = clamp((tt - times[i - 1]) / 0.35)
        a, b = self.line_x(path[i - 1], mx), self.line_x(path[i], mx)
        return a + (b - a) * ease_in_out(p), base - math.sin(p * math.pi) * 85

    def trail(self, d, tt, path, times, mx):
        """Үсэрсэн замын нумууд."""
        for i, t0 in enumerate(times):
            if tt >= t0 + 0.3:
                a, b = sorted((self.line_x(path[i], mx), self.line_x(path[i + 1], mx)))
                d.arc([a, self.LINE_Y - 62, b, self.LINE_Y + 18], 180, 360, fill=(255, 138, 60), width=5)

    def line(self, it):
        """Тоон хэрчим дээгүүр үсэрч тоолно (буцаж тоолж болно)."""
        tl, a, b = self.tl, it["from"], it["to"]
        mx = max(a, b)
        path = list(range(a, b + 1)) if a <= b else list(range(a, b - 1, -1))
        fwd, size = a <= b, 105
        tl.sound(0.1, SFX_WHOOSH)
        t, starts = 1.3, []
        for i, v in enumerate(path):
            c = self.num(v)
            tl.sound(t, SFX_POP)
            tl.sound(t + 0.3, c)
            starts.append(t)
            t += 0.3 + dur(c) + 0.25
        t_turn = t
        s = self.say(it["say"]) if it.get("say") else None
        if s is not None:
            tl.sound(t + 0.2, s)
            t += 0.2 + dur(s)
        length = t + 1.5 + self.extra

        def draw(fr, d, tt):
            n_on = sum(1 for x in starts if tt >= x)
            cur = path[n_on - 1] if n_on else None
            on = set(path[:n_on])
            self.draw_line(d, mx, lambda v: v in on or not fwd, ease_out(clamp((tt - 0.1) / 0.9)), hl=cur)
            if s is not None and tt >= t_turn:
                pa = ease_out(clamp((tt - t_turn) / 0.7))
                xa, xb = (W / 2 - 260, W / 2 + 260) if fwd else (W / 2 + 260, W / 2 - 260)
                xe, sg = xa + (xb - xa) * pa, 1 if fwd else -1
                d.line([xa, 190, xe, 190], fill=(67, 170, 80), width=12)
                d.polygon([(xe + 30 * sg, 190), (xe - 8 * sg, 166), (xe - 8 * sg, 214)], fill=(67, 170, 80))
                draw_text_center(d, "Тоо ихэснэ" if fwd else "Тоо багасна", W / 2, 130, 50 * pop(tt, t_turn), C_INK)
            x, y = self.hop_xy(tt, path, starts[1:], mx, size)
            paste_emoji(fr, it.get("emoji", "🐸"), x, y, size * pop(tt, 0.7))
            draw_your_turn(fr, tt, t_turn, length)
        tl.add(length, draw)

    def online(self, it, idx, total):
        """Үсрэгч хэд дээр байна?"""
        tl, n, mx = self.tl, it["n"], it.get("max", 10)
        q = self.say(f"{it['name']} хэд дээр байна вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + 3
        a = self.num(n)
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2

        def draw(fr, d, tt):
            ok = tt >= t_rev
            self.draw_line(d, mx, lambda v: True, hl=n if ok else None, hl_fill=C_OK, q=None if ok else n)
            x, y = self.hop_xy(tt, [n], [], mx, 105)
            paste_emoji(fr, it["emoji"], x, y - (6 * abs(math.sin(tt * 4)) if not ok else 0), 105 * pop(tt, 0.1))
            if ok:
                paste_emoji(fr, "⭐", x + 62, y - 62, 70 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def jumpto(self, it, idx, total):
        """Тоо хаана байна? 0-ээс үсэрч олно."""
        tl, n, mx = self.tl, it["n"], it.get("max", 10)
        q = self.say(f"{cap(NOM[n])} хаана байна вэ? Хуруугаараа заагаарай.")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        path, hops, t = list(range(n + 1)), [], t0 + 3
        for _ in range(n):
            tl.sound(t, SFX_POP)
            hops.append(t)
            t += 0.45
        t_rev = t + 0.05
        a = self.num(n)
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2

        def draw(fr, d, tt):
            ok = tt >= t_rev
            done = sum(1 for h in hops if tt >= h + 0.3)
            self.draw_line(d, mx, lambda v: v == 0 or v == mx or v <= done, hl=n if ok else None, hl_fill=C_OK)
            self.trail(d, tt, path, hops, mx)
            draw_tile(d, str(n), W / 2, 175, 130, 130, scale=pop(tt, 0.2), text_size=90, fill=C_HL)
            x, y = self.hop_xy(tt, path, hops, mx, 100)
            paste_emoji(fr, it["emoji"], x, y, 100 * pop(tt, 0.1))
            if ok:
                paste_emoji(fr, "⭐", x + 60, y - 60, 70 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    def jump(self, it, idx, total):
        """Эхний тооноос хэд үсрээд хаана очих вэ? steps: + баруун, − зүүн."""
        tl, st, k, mx = self.tl, it["start"], it["steps"], it.get("max", 10)
        end, sg = st + k, 1 if k > 0 else -1
        ex = it.get("expr")
        op = "+" if k > 0 else "−"
        if ex:   # "4 + 3 = ?": дөрвөөс баруун тийш гурав үсэрнэ
            q = self.say(f"{cap(NOM[st])} {OPS[op]} {NOM[abs(k)]} хэд вэ? {cap(ABL[st])} "
                         f"{'баруун' if k > 0 else 'зүүн'} тийш {ATTR[abs(k)]} удаа үсэрье.")
        else:
            q = self.say(f"{it['name']} {NOM[st]} дээр байна. {'Баруун' if k > 0 else 'Зүүн'} тийш "
                         f"{ATTR[abs(k)]} удаа үсэрнэ. Хэд дээр очих вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for j in range(3):
            tl.sound(t0 + j, SFX_TICK)
        path, hops, t = list(range(st, end + sg, sg)), [], t0 + 3
        for _ in range(abs(k)):
            tl.sound(t, SFX_POP)
            hops.append(t)
            t += 0.6
        t_rev = t + 0.05
        a = self.say(expr_sentence(st, op, abs(k), end)) if ex else self.num(end)
        toks = [str(st), op, str(abs(k)), "=", str(end)]
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2

        def draw(fr, d, tt):
            ok = tt >= t_rev
            self.draw_line(d, mx, lambda v: True, hl=end if ok else st if tt < t0 + 3 else None,
                           hl_fill=C_OK if ok else C_HL)
            self.trail(d, tt, path, hops, mx)
            if ex:
                self.expr_tiles(d, toks, 140, tt, [0.1 + i * 0.08 for i in range(5)], size=96, hidden=4, ok=ok)
            for j in range(0 if ex else abs(k)):   # хэдэн удаа, аль зүг рүү: сум тус бүр нэг үсрэлт
                xc, sc = W / 2 + (j - (abs(k) - 1) / 2) * 92, pop(tt, 0.6 + j * 0.2)
                if sc > 0.05:
                    col = (67, 170, 80) if j < sum(1 for h in hops if tt >= h) else (255, 138, 60)
                    d.line([xc - 28 * sg * sc, 140, xc + 10 * sg * sc, 140], fill=col, width=12)
                    d.polygon([(xc + 34 * sg * sc, 140), (xc + 4 * sg * sc, 140 - 22 * sc),
                               (xc + 4 * sg * sc, 140 + 22 * sc)], fill=col)
            x, y = self.hop_xy(tt, path, hops, mx, 100)
            paste_emoji(fr, it["emoji"], x, y, 100 * pop(tt, 0.1))
            if ok:
                paste_emoji(fr, "⭐", x + 60, y - 60, 70 * pop(tt, t_rev))
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    # -- хөрш тоо -------------------------------------------------------
    def house(self, fr, d, x, text, emoji, color, s=1.0, ok=False, cy=370):
        """Дээвэртэй байшин: цонхонд нь амьтан, доор нь тоо."""
        if s <= 0.05:
            return
        w, h = 230 * s, 250 * s
        top, bot = cy - h / 2, cy + h / 2
        d.rounded_rectangle([x - w / 2 + 6, top + 8, x + w / 2 + 6, bot + 8], 18, fill=M.C_SHADOW)
        d.rounded_rectangle([x - w / 2, top, x + w / 2, bot], 18, fill=C_WHITE, outline=color, width=6)
        d.polygon([(x - w * 0.6, top + 6), (x, top - 105 * s), (x + w * 0.6, top + 6)], fill=color)
        if emoji:
            paste_emoji(fr, emoji, x, cy - 60 * s, 105 * s)
        draw_tile(d, text, x, cy + 58 * s, 120 * s, 105 * s, text_size=76 * s,
                  fill=(255, 246, 205) if text == "?" else C_OK if ok else C_WHITE,
                  color=(235, 70, 70) if text == "?" else None)

    def neighbors(self, it):
        """Тоо, бага хөрш, их хөрш."""
        tl, n, who = self.tl, it["n"], it["who"]
        c = self.num(n)
        s1 = self.say(f"{cap(GEN[n])} бага хөрш нь {NOM[n - 1]}.")
        s2 = self.say(f"{cap(GEN[n])} их хөрш нь {NOM[n + 1]}.")
        s3 = self.say(it["say"]) if it.get("say") else None
        tl.sound(0.1, SFX_POP)
        tl.sound(0.5, c)
        t1 = 0.5 + dur(c) + 0.5
        tl.sound(t1, SFX_POP)
        tl.sound(t1 + 0.2, s1)
        t2 = t1 + 0.2 + dur(s1) + 0.5
        tl.sound(t2, SFX_POP)
        tl.sound(t2 + 0.2, s2)
        t = t2 + 0.2 + dur(s2)
        t_turn = t + 0.1
        if s3 is not None:
            tl.sound(t + 0.4, s3)
            t += 0.4 + dur(s3)
        length = t + 1.8 + self.extra

        def draw(fr, d, tt):
            xs = [W / 2 - 310, W / 2, W / 2 + 310]
            for k, t0 in enumerate((t1, 0.1, t2)):
                self.house(fr, d, xs[k], str(n - 1 + k), who[k], HOUSE_COLORS[k], pop(tt, t0))
            for k, t0, name in ((0, t1, "бага хөрш"), (2, t2, "их хөрш")):
                if tt >= t0 + 0.2:
                    draw_text_center(d, name, xs[k], 560, 46 * pop(tt, t0 + 0.2), C_INK)
            draw_your_turn(fr, tt, t_turn, length)
        tl.add(length, draw)

    def neighbor(self, it, idx, total):
        """Хөршийг олох асуулт."""
        tl, n, side, who = self.tl, it["n"], it["side"], it["who"]
        hide = {"small": [0], "big": [2], "both": [0, 2], "mid": [1]}[side]
        q = self.say({"small": f"{cap(GEN[n])} бага хөрш аль тоо вэ?", "big": f"{cap(GEN[n])} их хөрш аль тоо вэ?",
                      "both": f"{cap(GEN[n])} хоёр хөрш аль тоонууд вэ?",
                      "mid": f"{cap(NOM[n - 1])} ба {GEN[n + 1]} дунд аль тоо байна вэ?"}[side])
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + 3
        a = self.say(f"{cap(NOM[n - 1])} ба {NOM[n + 1]}.") if side == "both" else self.num(n - 1 + hide[0])
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, a)
        length = t_rev + 0.15 + dur(a) + 1.4 + self.extra / 2

        def draw(fr, d, tt):
            ok = tt >= t_rev
            xs = [W / 2 - 310, W / 2, W / 2 + 310]
            for k in range(3):
                hid = k in hide
                s = pop(tt, t_rev, 0.4) if hid and ok else 1
                shut = hid and not ok
                self.house(fr, d, xs[k], "?" if shut else str(n - 1 + k), None if shut else who[k],
                           HOUSE_COLORS[k], (0.6 + 0.4 * s) * pop(tt, 0.1 + 0.15 * k), ok=hid and ok)
                if hid and ok:
                    paste_emoji(fr, "⭐", xs[k] + 110, 270, 70 * pop(tt, t_rev))
                if k != 1 and side != "mid":
                    draw_text_center(d, "бага хөрш" if k == 0 else "их хөрш", xs[k], 560, 46,
                                     C_INK if hid else C_GRAY)
            self.countdown(d, tt, t0)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    # -- тооны бүтэц: тооны байшин ------------------------------------
    def bond_house(self, fr, d, tt, n, rows, cur, hx=930, appear=0.05, hide=None, ok=False):
        """Дээвэр дээр n, доор нь мөр бүрт a | b. rows: [(a, b, гарах хугацаа)]. cur: идэвхтэй мөр."""
        s = pop(tt, appear, 0.5)
        if s <= 0.05:
            return
        k = max(1, len(rows))
        rh = min(92, 330 / k)
        bw = 330
        roof_b = 250 if k > 1 else 300
        top = roof_b - 150
        body_b = roof_b + k * rh + 24
        color = (255, 170, 120)
        d.rounded_rectangle([hx - bw / 2 + 6, roof_b + 6, hx + bw / 2 + 6, body_b + 6], 18, fill=M.C_SHADOW)
        d.rounded_rectangle([hx - bw / 2, roof_b, hx + bw / 2, body_b], 18, fill=C_WHITE, outline=color, width=6)
        d.polygon([(hx - bw / 2 - 40, roof_b + 4), (hx, top), (hx + bw / 2 + 40, roof_b + 4)], fill=color)
        draw_tile(d, str(n), hx, roof_b - 52, 110, 92, scale=s, text_size=70)
        d.line([hx, roof_b + 12, hx, body_b - 12], fill=(232, 214, 186), width=5)
        for j, (a, b, t0) in enumerate(rows):
            if tt < t0:
                continue
            y = roof_b + 12 + rh * (j + 0.5)
            sc = pop(tt, t0, 0.4)
            on = j == cur
            if on:
                d.rounded_rectangle([hx - bw / 2 + 14, y - rh / 2 + 4, hx + bw / 2 - 14, y + rh / 2 - 4], 14, fill=C_HL)
            for x, v, side in ((hx - 80, a, "a"), (hx + 80, b, "b")):
                hid = hide == side and not ok
                fill = C_OK if (hide == side and ok) else (255, 246, 205) if hid else C_WHITE
                draw_tile(d, "?" if hid else str(v), x, y, rh * 0.95, rh * 0.82, scale=sc, text_size=rh * 0.6,
                          fill=fill, color=(235, 70, 70) if hid else None)

    @staticmethod
    def bond_objs(fr, tt, n, e, a_prev, a_cur, t_move, cx=390, cy=360, gone=None):
        """n зүйлийг a | n-a гэж хоёр бүлэгт хуваана. a өөрчлөгдөхөд зөөлөн шилжинэ."""
        size = min(88, 470 / (n + 1))
        step = size * 1.25
        g = 55
        p = ease_in_out((tt - t_move) / 0.6) if tt > t_move else 0
        for i in range(n):
            x0 = cx + (i - (n - 1) / 2) * step + (-g if i < a_prev else g)
            x1 = cx + (i - (n - 1) / 2) * step + (-g if i < a_cur else g)
            paste_emoji(fr, e, x0 + (x1 - x0) * p, cy, size * pop(tt, 0.1 + i * 0.06))

    def bond(self, it):
        tl, n = self.tl, it["n"]
        e = it.get("emoji", "🍎")
        pairs = [(a, n - a) for a in range(1, n)]
        tl.sound(0.05, SFX_POP)
        na = self.num(n)
        tl.sound(0.4, na)
        t = 0.4 + dur(na) + 0.5
        intro = self.say(it["say"]) if it.get("say") else None
        if intro is not None:
            tl.sound(t, intro)
            t += dur(intro) + 0.4
        rows = []
        for a, b in pairs:
            tl.sound(t, SFX_WHOOSH)
            sen = self.say(f"{cap(NOM[n])} бол {NOM[a]} ба {NOM[b]}.")
            tl.sound(t + 0.5, sen)
            rows.append((a, b, t))
            t += 0.5 + dur(sen) + 0.7
        length = t + 1.2 + self.extra

        def draw(fr, d, tt):
            cur = max([j for j, r in enumerate(rows) if r[2] <= tt], default=-1)
            a_cur = rows[cur][0] if cur >= 0 else 0
            a_prev = rows[cur - 1][0] if cur > 0 else 0
            t_move = rows[cur][2] if cur >= 0 else 0
            if cur < 0:
                a_prev = a_cur = 0
            self.bond_objs(fr, tt, n, e, a_prev, a_cur, t_move)
            if cur >= 0 and tt > t_move + 0.4:
                for x, v in ((390 - 150, a_cur), (390 + 150, n - a_cur)):
                    draw_tile(d, str(v), x, 560, 110, 96, scale=pop(tt, t_move + 0.4), text_size=66,
                              fill=(255, 246, 205))
            self.bond_house(fr, d, tt, n, rows, cur)
            draw_your_turn(fr, tt, rows[-1][2] + 0.6, length)
        tl.add(length, draw)

    def bondq(self, it, idx, total):
        tl, n, a = self.tl, it["n"], it["a"]
        b = n - a
        hide = it.get("hide", "b")
        e = it.get("emoji", "🍎")
        q = self.say(f"{cap(NOM[n])} бол {NOM[a]} ба хэд вэ?" if hide == "b" else f"{cap(NOM[n])} бол хэд ба {NOM[b]} вэ?")
        tl.sound(0.05, SFX_POP)
        tl.sound(0.5, q)
        t0 = 0.5 + dur(q) + 0.3
        for k in range(3):
            tl.sound(t0 + k, SFX_TICK)
        t_rev = t0 + 3
        ans = self.say(f"{cap(NOM[n])} бол {NOM[a]} ба {NOM[b]}.")
        tl.sound(t_rev, SFX_DING)
        tl.sound(t_rev + 0.15, ans)
        length = t_rev + 0.15 + dur(ans) + 1.4 + self.extra / 2
        rows = [(a, b, 0.2)]

        def draw(fr, d, tt):
            ok = tt >= t_rev
            self.bond_objs(fr, tt, n, e, a, a, 0)
            self.bond_house(fr, d, tt, n, rows, -1, hide=hide, ok=ok)
            if ok:
                paste_emoji(fr, "⭐", 930 + 190, 200, 80 * pop(tt, t_rev))
            self.countdown(d, tt, t0, cx=390, cy=590)
            self.progress(d, idx, total, ok)
        tl.add(length, draw)

    # -- угсралт -------------------------------------------------------
    def build(self):
        self.intro()
        for sec in self.cfg["sections"]:
            self.section(sec)
            items = sec["items"]
            quizzes = [it for it in items if it["type"] in ("howmany", "missing", "expr", "which", "find", "online", "jumpto", "jump", "jumps", "hopto", "neighbor", "bondq")
                       or (it["type"] in ("add", "sub") and it.get("story"))
                       or (it["type"] == "split" and it.get("quiz"))]
            qi = 0
            for it in items:
                ty = it["type"]
                if it in quizzes:
                    args = (qi, len(quizzes))
                    qi += 1
                else:
                    args = ()
                if ty == "add":
                    self._arith(it, "+", *args)
                elif ty == "sub":
                    self._arith(it, "−", *args)
                else:
                    getattr(self, ty)(it, *args)
        self.outro()
        return self.tl
