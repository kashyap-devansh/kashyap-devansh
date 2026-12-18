"""Generate the animated SVGs for the GitHub profile README."""
import os, sys
from html import escape as esc

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

BG, PANEL, BORDER = "#0d0d14", "#13131f", "#2b2545"
PURPLE, BLUE, GREEN, YELLOW, RED = "#bb86fc", "#7aa2f7", "#9ece6a", "#e0af68", "#f7768e"
TEXT, DIM = "#c0caf5", "#565f89"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def pct(t, D):
    return f"{max(0.0, min(100.0, t / D * 100)):.3f}%"


class Anim:
    """Collects CSS keyframes. Every animated element gets its own class."""

    def __init__(self, D, loop=True):
        self.D, self.loop, self.css, self.n = D, loop, [], 0

    def _new(self, frames, extra=""):
        self.n += 1
        name = f"a{self.n}"
        it = "infinite" if self.loop else "1"
        fill = "" if self.loop else " both"
        self.css.append(f"@keyframes {name}{{{frames}}}"
                        f".{name}{{animation:{name} {self.D}s linear {it}{fill};{extra}}}")
        return name

    def show(self, start, end=None, fade=0.25):
        """Visible from start (fading in) until end (fading out); None = until the cycle ends."""
        D = self.D
        if end is None:
            end = D - 0.4 if self.loop else D
        k = [f"0%{{opacity:0}}", f"{pct(start, D)}{{opacity:0}}", f"{pct(start + fade, D)}{{opacity:1}}"]
        if self.loop or end < D:
            k += [f"{pct(end, D)}{{opacity:1}}", f"{pct(end + 0.2, D)}{{opacity:0}}", "100%{opacity:0}"]
        else:
            k += ["100%{opacity:1}"]
        return self._new("".join(k), "opacity:0")

    def frame(self, start, end):
        """Hard cut visibility (for step-by-step frames)."""
        D, e = self.D, 0.001
        k = ["0%{opacity:0}"]
        if start > 0:
            k.append(f"{pct(start - e, D)}{{opacity:0}}")
        k.append(f"{pct(start, D)}{{opacity:1}}")
        k.append(f"{pct(end - e, D)}{{opacity:1}}")
        if end < D:
            k.append(f"{pct(end, D)}{{opacity:0}}")
            k.append("100%{opacity:0}")
        return self._new("".join(k), "opacity:0")

    def typing(self, start, dur, chars, end=None):
        """Clip rect that reveals text one character at a time."""
        D = self.D
        if end is None:
            end = D - 0.4 if self.loop else D
        k = [f"0%{{transform:scaleX(0)}}",
             f"{pct(start, D)}{{transform:scaleX(0);animation-timing-function:steps({chars},end)}}",
             f"{pct(start + dur, D)}{{transform:scaleX(1)}}"]
        if self.loop:
            k += [f"{pct(end, D)}{{transform:scaleX(1)}}", f"{pct(end + 0.01, D)}{{transform:scaleX(0)}}",
                  "100%{transform:scaleX(0)}"]
        else:
            k += ["100%{transform:scaleX(1)}"]
        return self._new("".join(k), "transform-box:fill-box;transform-origin:0 0;transform:scaleX(0)")

    def keyed(self, prop, points, extra=""):
        """points: list of (time, value) for one CSS property."""
        D = self.D
        k = "".join(f"{pct(t, D)}{{{prop}:{v}}}" for t, v in points)
        return self._new(k, extra)

    def style(self):
        return "<style>" + "".join(self.css) + "</style>"


def svg(w, h, anim, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'{anim.style()}'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{BORDER}"/>'
            f'{body}</svg>')


def t(x, y, s, fill=TEXT, size=13, font=MONO, weight=None, cls=None, length=None, anchor=None):
    a = f' class="{cls}"' if cls else ""
    a += f' font-weight="{weight}"' if weight else ""
    a += f' textLength="{length}" lengthAdjust="spacingAndGlyphs"' if length else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-family="{font}" '
            f'xml:space="preserve"{a}>{esc(s)}</text>')


def typed(anim, uid, x, y, s, start, dur, size, fill=TEXT, end=None):
    cw = size * 0.6
    w = len(s) * cw
    c = anim.typing(start, dur, len(s), end)
    return (f'<clipPath id="{uid}"><rect class="{c}" x="{x}" y="{y - size}" width="{w + 1}" height="{size * 1.5}"/></clipPath>'
            f'<g clip-path="url(#{uid})">{t(x, y, s, fill, size, length=w)}</g>')


def card_head(name, tag, sub, w):
    tw = len(tag) * 6.6 + 18
    return (t(24, 42, name, PURPLE, 22, SANS, "700") +
            f'<rect x="{w - 24 - tw}" y="24" width="{tw}" height="24" rx="12" fill="none" stroke="{BORDER}"/>' +
            t(w - 24 - tw / 2, 40, tag, DIM, 11, MONO, anchor="middle") +
            t(24, 66, sub, DIM, 13, SANS) +
            f'<line x1="24" y1="84" x2="{w - 24}" y2="84" stroke="{BORDER}"/>')


# ───────────────────────────── header ─────────────────────────────
def header():
    W, H, fs = 900, 272, 15
    cw = fs * 0.6
    a = Anim(8.0, loop=False)
    b = []
    b.append(f'<rect x="1" y="1" width="{W-2}" height="34" rx="13" fill="{PANEL}"/>'
             f'<rect x="1" y="22" width="{W-2}" height="13" fill="{PANEL}"/>'
             f'<line x1="1" y1="35" x2="{W-1}" y2="35" stroke="{BORDER}"/>')
    for i, c in enumerate([RED, YELLOW, GREEN]):
        b.append(f'<circle cx="{22 + i * 20}" cy="18" r="6" fill="{c}"/>')
    b.append(t(W / 2, 23, "devansh@arch: ~", DIM, 12, MONO, anchor="middle"))

    x0, y, lh = 28, 70, 27
    prompt = "devansh@arch ~ $ "

    def prompt_at(yy, cls=None):
        g = f'<g class="{cls}">' if cls else "<g>"
        return (g + t(x0, yy, "devansh@arch", PURPLE, fs, length=12 * cw) +
                t(x0 + 13 * cw, yy, "~", BLUE, fs) + t(x0 + 15 * cw, yy, "$", GREEN, fs) + "</g>")

    px = x0 + len(prompt) * cw
    T = 0.3
    steps = [
        ("whoami", [("Devansh Kashyap", PURPLE), ("  ·  CS student, year 2  ·  Arch Linux + Neovim", TEXT)]),
        ("cat approach.txt", [("I learn a topic by building the thing it's about. From scratch, no libraries.", TEXT)]),
        ("ls ~/projects", [("ark/  curio/  scrive/  dsa-animator/  vision-box/  ledger/  uno-engine/", BLUE)]),
    ]
    for i, (cmd, out) in enumerate(steps):
        b.append(prompt_at(y, a.show(T, fade=0.05)))
        dur = len(cmd) * 0.07
        b.append(typed(a, f"h{i}", px, y, cmd, T + 0.25, dur, fs))
        T += 0.25 + dur + 0.3
        y += lh
        cls = a.show(T, fade=0.15)
        xx, parts = x0, []
        for s, col in out:
            parts.append(t(xx, y, s, col, fs, length=len(s) * cw))
            xx += len(s) * cw
        b.append(f'<g class="{cls}">' + "".join(parts) + "</g>")
        T += 0.45
        y += lh + 6
    b.append(prompt_at(y, a.show(T, fade=0.05)))
    blink = Anim(1.0)
    blink.css = a.css  # share the style sheet
    blink.n = a.n
    cur = blink._new("0%,49%{opacity:1}50%,100%{opacity:0}")
    b.append(f'<g class="{a.show(T, fade=0.05)}"><rect class="{cur}" x="{px}" y="{y - fs + 2}" width="{cw}" height="{fs + 2}" fill="{PURPLE}"/></g>')
    return svg(W, H, a, "".join(b), "Terminal: whoami, approach, projects")


# ───────────────────────────── Ark ─────────────────────────────
def ark():
    W, H, fs = 460, 290, 12
    cw = fs * 0.6
    a = Anim(10.0)
    b = [card_head("Ark", "C++ · database engine", "SQL-like queries over typed tables, saved to disk", W)]
    y = 114
    b.append(t(24, y, "ark>", GREEN, fs))
    q = "SELECT name, grade FROM students WHERE grade > 90;"
    b.append(typed(a, "aq", 24 + 5 * cw, y, q, 0.4, 2.2, fs))
    # pipeline chips
    chips, cx, T = ["tokenize", "parse", "execute"], 24, 2.9
    for i, c in enumerate(chips):
        w = len(c) * 7.2 + 20
        on = a.show(T + i * 0.45, fade=0.15)
        b.append(f'<rect x="{cx}" y="{y + 16}" width="{w}" height="22" rx="11" fill="none" stroke="{BORDER}"/>')
        b.append(t(cx + w / 2, y + 31, c, DIM, 12, anchor="middle"))
        b.append(f'<g class="{on}"><rect x="{cx}" y="{y + 16}" width="{w}" height="22" rx="11" fill="{PURPLE}" fill-opacity="0.15" stroke="{PURPLE}"/>'
                 + t(cx + w / 2, y + 31, c, PURPLE, 12, anchor="middle") + "</g>")
        if i < 2:
            b.append(t(cx + w + 6, y + 31, "→", DIM, 12))
        cx += w + 24
    # result table
    T = 4.4
    rows = [("name", "grade"), ("Alice", "95.5"), ("Meera", "92.0"), ("Kabir", "91.5")]
    tx, ty, c1, c2, rh = 24, y + 58, 120, 80, 22
    for i, (n, g) in enumerate(rows):
        cls = a.show(T + i * 0.35, fade=0.2)
        yy = ty + i * rh
        fill = PANEL if i == 0 else "none"
        col = PURPLE if i == 0 else TEXT
        b.append(f'<g class="{cls}"><rect x="{tx}" y="{yy}" width="{c1 + c2}" height="{rh}" fill="{fill}" stroke="{BORDER}"/>'
                 f'<line x1="{tx + c1}" y1="{yy}" x2="{tx + c1}" y2="{yy + rh}" stroke="{BORDER}"/>'
                 + t(tx + 10, yy + 15, n, col, fs) + t(tx + c1 + 10, yy + 15, g, col if i == 0 else YELLOW, fs) + "</g>")
    b.append(f'<g class="{a.show(T + 1.6)}">' + t(tx + c1 + c2 + 18, ty + 2 * rh + 15, "3 rows", DIM, fs) + "</g>")
    return svg(W, H, a, "".join(b), "Ark: a SQL query being tokenized, parsed and executed")


# ───────────────────────────── Curio ─────────────────────────────
def curio():
    W, H, fs, lh = 460, 290, 12, 18
    cw = fs * 0.6
    code = ["make whole n", "make whole fact", "set n = 5", "set fact = 1", "while n > 1 do",
            "    set fact = fact * n", "    set n = n - 1", "endwhile", 'print "5! = {fact}<nl>"']
    kw = {"make", "set", "while", "do", "endwhile", "print", "whole"}
    seq, n, f = [], None, None
    seq += [(0, "—", "—"), (1, "—", "—"), (2, "5", "—"), (3, "5", "1")]
    n, f = 5, 1
    while True:
        seq.append((4, str(n), str(f)))
        if not n > 1:
            break
        f *= n; seq.append((5, str(n), str(f)))
        n -= 1; seq.append((6, str(n), str(f)))
        seq.append((7, str(n), str(f)))
    seq.append((8, str(n), str(f)))
    S = 0.42
    D = len(seq) * S + 2.6
    a = Anim(D)
    b = [card_head("Curio", "C · language", "My own language: tokenizer, symbol table, interpreter", W)]
    x0, y0 = 24, 108
    for i, line in enumerate(code):
        y = y0 + i * lh
        b.append(t(x0, y, f"{i + 1}", DIM, 11))
        # light syntax colouring, word by word on a fixed grid
        col_x, word = x0 + 20, ""
        parts = line.replace('"', ' " ').split(" ") if False else None
        xx = x0 + 20
        tok = ""
        for ch in line + "\0":
            if ch in " \0" or ch == '"':
                if tok:
                    c = PURPLE if tok in kw else (YELLOW if tok.isdigit() else TEXT)
                    if tok.startswith('"') or tok.endswith('"'):
                        c = GREEN
                    b.append(t(xx, y, tok, c, fs, length=len(tok) * cw))
                    xx += len(tok) * cw
                    tok = ""
                if ch == " ":
                    xx += cw
                elif ch == '"':
                    tok = '"'
                    # take the whole string literal
                    rest = line[line.index('"'):]
                    b.append(t(xx, y, rest, GREEN, fs, length=len(rest) * cw))
                    break
            else:
                tok += ch
    # symbol table panel
    px, py, pw = 282, 96, 154
    b.append(f'<rect x="{px}" y="{py}" width="{pw}" height="86" rx="8" fill="{PANEL}" stroke="{BORDER}"/>')
    b.append(t(px + 12, py + 20, "symbol table", DIM, 11))
    b.append(t(px + 12, py + 46, "n", TEXT, fs) + t(px + 52, py + 46, "whole", DIM, 11))
    b.append(t(px + 12, py + 70, "fact", TEXT, fs) + t(px + 52, py + 70, "whole", DIM, 11))
    b.append(f'<rect x="{px}" y="{py + 100}" width="{pw}" height="50" rx="8" fill="{PANEL}" stroke="{BORDER}"/>')
    b.append(t(px + 12, py + 120, "stdout", DIM, 11))
    for i, (ln, nv, fv) in enumerate(seq):
        st, en = i * S, (i + 1) * S if i < len(seq) - 1 else D - 0.2
        cls = a.frame(st, en)
        y = y0 + ln * lh
        g = [f'<rect x="{x0 + 14}" y="{y - 13}" width="{px - x0 - 26}" height="{lh}" rx="4" fill="{PURPLE}" fill-opacity="0.16"/>',
             t(x0 + 8, y, "▸", PURPLE, 11),
             t(px + pw - 12, py + 46, nv, YELLOW, fs, anchor="end"),
             t(px + pw - 12, py + 70, fv, YELLOW, fs, anchor="end")]
        if ln == 8:
            g.append(t(px + 12, py + 140, "5! = 120", GREEN, fs))
        b.append(f'<g class="{cls}">' + "".join(g) + "</g>")
    return svg(W, H, a, "".join(b), "Curio: a factorial program running line by line with its symbol table")


# ───────────────────────────── Scrive ─────────────────────────────
def scrive():
    W, H, fs, lh = 460, 290, 12, 19
    cw = fs * 0.6
    base = ["# todo", "- finish the parser", "- fix the cursor bug", ""]
    frames = []  # (key, mode, lines, (row, col), cmdline, dur)

    def add(key, mode, lines, cur, cmd="", dur=0.6):
        frames.append((key, mode, list(lines), cur, cmd, dur))

    add("", "NORMAL", base, (0, 0), dur=1.0)
    add("j", "NORMAL", base, (1, 0))
    add("j", "NORMAL", base, (2, 0))
    add("j", "NORMAL", base, (3, 0))
    add("i", "INSERT", base, (3, 0), dur=0.5)
    txt = "- write tests"
    for k in range(1, len(txt) + 1):
        lines = base[:3] + [txt[:k]]
        add(txt[k - 1] if txt[k - 1] != " " else "␣", "INSERT", lines, (3, k), dur=0.11)
    done = base[:3] + [txt]
    add("Esc", "NORMAL", done, (3, len(txt) - 1), dur=0.7)
    add(":", "COMMAND", done, (3, len(txt) - 1), ":", 0.35)
    add("w", "COMMAND", done, (3, len(txt) - 1), ":w", 0.6)
    add("Enter", "NORMAL", done, (3, len(txt) - 1), '"notes.txt" written', 2.2)
    D = sum(f[5] for f in frames)
    a = Anim(D)
    b = [card_head("Scrive", "C++ · text editor", "A Vim-style modal editor, drawn on the raw terminal", W)]
    x0, y0 = 24, 112
    b.append(f'<rect x="{x0}" y="{y0 - 18}" width="{W - 48}" height="{lh * 4 + 16}" rx="6" fill="{PANEL}"/>')
    for i in range(4):
        b.append(t(x0 + 10, y0 + i * lh, f"{i + 1}", DIM, 11))
    tx = x0 + 34
    sy = y0 + lh * 4 + 22
    colors = {"NORMAL": PURPLE, "INSERT": GREEN, "COMMAND": YELLOW}
    T = 0.0
    for key, mode, lines, (r, c), cmd, dur in frames:
        cls = a.frame(T, T + dur)
        g = []
        for i, ln in enumerate(lines):
            if ln:
                col = PURPLE if ln.startswith("#") else TEXT
                g.append(t(tx, y0 + i * lh, ln, col, fs, length=len(ln) * cw))
        cx, cy = tx + c * cw, y0 + r * lh
        if mode == "INSERT":
            g.append(f'<rect x="{cx}" y="{cy - 11}" width="2" height="15" fill="{GREEN}"/>')
        elif mode == "NORMAL":
            ch = lines[r][c] if c < len(lines[r]) else " "
            g.append(f'<rect x="{cx}" y="{cy - 11}" width="{cw}" height="15" fill="{PURPLE}"/>')
            g.append(t(cx, cy, ch, BG, fs, length=cw))
        mc = colors[mode]
        lbl = f"-- {mode} --"
        g.append(f'<rect x="{x0}" y="{sy - 15}" width="{W - 48}" height="22" rx="4" fill="{mc}" fill-opacity="0.14"/>')
        g.append(t(x0 + 10, sy, lbl, mc, fs, weight="700"))
        g.append(t(x0 + 140, sy, "notes.txt", TEXT, fs))
        g.append(t(W - 34, sy, f"{r + 1}:{c + 1}", DIM, fs, anchor="end"))
        if cmd:
            g.append(t(x0, sy + 26, cmd, YELLOW if cmd.startswith(":") else GREEN, fs))
        if key:
            g.append(f'<rect x="{W - 24 - 56}" y="96" width="50" height="22" rx="5" fill="none" stroke="{DIM}"/>')
            g.append(t(W - 24 - 31, 111, key, TEXT, 12, anchor="middle"))
        b.append(f'<g class="{cls}">' + "".join(g) + "</g>")
        T += dur
    return svg(W, H, a, "".join(b), "Scrive: moving in normal mode, typing in insert mode, saving with :w")


# ───────────────────────────── DSA/Animator ─────────────────────────────
def dsa():
    W, H = 460, 290
    vals = [4, 1, 6, 3, 7, 2, 5]
    n = len(vals)
    arr = list(range(n))  # arr[pos] = bar id
    steps = []  # (positions{id:pos}, comparing ids, sorted ids, code line, comps, swaps)
    comps = swaps = 0
    sorted_ids = set()
    steps.append(({i: i for i in range(n)}, (), set(), -1, 0, 0))
    for i in range(n - 1):
        for j in range(n - 1 - i):
            comps += 1
            pos = {arr[p]: p for p in range(n)}
            steps.append((pos, (arr[j], arr[j + 1]), set(sorted_ids), 2, comps, swaps))
            if vals[arr[j]] > vals[arr[j + 1]]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                pos = {arr[p]: p for p in range(n)}
                steps.append((pos, (arr[j], arr[j + 1]), set(sorted_ids), 3, comps, swaps))
        sorted_ids.add(arr[n - 1 - i])
    sorted_ids.add(arr[0])
    pos = {arr[p]: p for p in range(n)}
    steps.append((pos, (), set(sorted_ids), -1, comps, swaps))
    S = 0.3
    D = len(steps) * S + 2.0
    a = Anim(D)
    b = [card_head("DSA/Animator", "JS · visualizer", "Runs the real code, highlights each line as it executes", W)]
    bx, base, bw, gap, unit = 28, 250, 22, 8, 18
    pts = {i: [] for i in range(n)}
    cols = {i: [] for i in range(n)}
    for k, (pos, cmp, srt, _, _, _) in enumerate(steps):
        tt = k * S
        for i in range(n):
            pts[i].append((tt, f"translateX({pos[i] * (bw + gap)}px)"))
            c = GREEN if i in srt else (YELLOW if i in cmp else PURPLE)
            cols[i].append((tt, c))
    for i in range(n):
        pts[i].append((D - 0.5, pts[i][-1][1]))
        pts[i].append((D - 0.15, "translateX(" + str(i * (bw + gap)) + "px)"))
        pts[i].append((D, "translateX(" + str(i * (bw + gap)) + "px)"))
        cols[i].append((D - 0.5, GREEN)); cols[i].append((D - 0.15, PURPLE)); cols[i].append((D, PURPLE))
        m = a.keyed("transform", pts[i])
        f = a.keyed("fill", cols[i])
        h = vals[i] * unit
        b.append(f'<g class="{m}"><rect class="{f}" x="{bx}" y="{base - h}" width="{bw}" height="{h}" rx="3" fill="{PURPLE}"/></g>')
    b.append(f'<line x1="{bx - 6}" y1="{base + 1}" x2="{bx + n * (bw + gap)}" y2="{base + 1}" stroke="{BORDER}"/>')
    # code panel
    code = ["for i in 0 .. n-1:", "  for j in 0 .. n-i-2:", "    if a[j] > a[j+1]:", "      swap(a[j], a[j+1])"]
    cx, cy, lh, fs = 248, 112, 20, 11.5
    b.append(f'<rect x="{cx - 8}" y="{cy - 18}" width="{W - 24 - cx + 8}" height="{lh * 4 + 14}" rx="6" fill="{PANEL}"/>')
    for i, ln in enumerate(code):
        b.append(t(cx, cy + i * lh, ln, TEXT, fs, length=len(ln) * fs * 0.6))
    b.append(t(cx, 232, "comparisons", DIM, 11) + t(cx, 252, "swaps", DIM, 11))
    for k, (_, _, _, line, c, s) in enumerate(steps):
        st = k * S
        en = (k + 1) * S if k < len(steps) - 1 else D - 0.3
        cls = a.frame(st, en)
        g = []
        if line >= 0:
            g.append(f'<rect x="{cx - 6}" y="{cy + line * lh - 13}" width="{W - 24 - cx + 4}" height="{lh - 2}" rx="4" fill="{YELLOW}" fill-opacity="0.16"/>')
        g.append(t(W - 30, 232, str(c), YELLOW, 12, anchor="end"))
        g.append(t(W - 30, 252, str(s), YELLOW, 12, anchor="end"))
        b.append(f'<g class="{cls}">' + "".join(g) + "</g>")
    return svg(W, H, a, "".join(b), "DSA/Animator: bubble sort with the code line and counters in sync")


for name, fn in [("header", header), ("ark", ark), ("curio", curio), ("scrive", scrive), ("dsa-animator", dsa)]:
    with open(os.path.join(OUT, f"{name}.svg"), "w") as fh:
        fh.write(fn())
    print("wrote", name)
