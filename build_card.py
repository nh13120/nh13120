"""Build the four animated header-card SVGs (desktop/mobile x dark/light) into assets/.

All text is converted to outlined paths, so the SVGs load no fonts or files.
Motion is plain CSS inside each SVG. Every element's resting style is the finished card,
so with prefers-reduced-motion (animations off) the card is static and complete.
Fonts: Geist v1.9.2 static TTFs from github.com/vercel/geist-font, copied into fonts/.
Run: .venv/bin/python build_card.py
"""
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
ACCENT = "#E8590C"
THEMES = {
    "light": dict(bg="#FFFFFF", border="#E4E4E7", name="#09090B", strong="#18181B",
                  muted="#52525B", mono="#71717A", edge="#A1A1AA", node="#3F3F46"),
    "dark": dict(bg="#0D1117", border="#30363D", name="#F4F4F5", strong="#E4E4E7",
                 muted="#A1A1AA", mono="#8B949E", edge="#6E7681", node="#C9D1D9"),
}
NAME = "Nicolas Hong"
LINE1 = "I build AI agents and the orchestration behind them."
LINE2 = "Who does what, which rules they follow, and how their work gets checked."
TAGS = "MIT Sloan / L’Oréal / MIT Media Lab"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


class Font:
    def __init__(self, file):
        path = str(HERE / "fonts" / file)
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)  # applies kerning
        return [(self.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def advances(self, text, size):
        """x offset after each glyph, for the typing animation."""
        s, out, cx = size / self.upem, [], 0
        for g in self.shape(text):
            cx += g[1] * s
            out.append(cx)
        return out

    def width(self, text, size):
        return (self.advances(text, size) or [0])[-1]

    def path(self, text, x, y, size, color, cls=""):
        s = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        cx = 0
        for name, adv, dx, dy in self.shape(text):
            self.glyphs[name].draw(TransformPen(pen, (s, 0, 0, -s, x + (cx + dx) * s, y - dy * s)))
            cx += adv
        c = f' class="{cls}"' if cls else ""
        return f'<path{c} fill="{color}" d="{pen.getCommands()}"/>'


SEMI, MED, REG, MONO = (Font(f) for f in
                        ("Geist-SemiBold.ttf", "Geist-Medium.ttf", "Geist-Regular.ttf", "GeistMono-Regular.ttf"))


class Anim:
    """Collects SVG elements and their CSS keyframes."""
    def __init__(self):
        self.els, self.css, self.n = [], [], 0

    def uid(self, prefix):
        self.n += 1
        return f"{prefix}{self.n}"

    def style(self):
        return "<style>" + "".join(self.css) + REDUCED + "</style>"


def typed(a, font, text, x, y, size, color, t, start, cps=30, blink=True):
    """Text revealed glyph by glyph behind an orange cursor, once. Returns when typing ends.
    blink=False for a line that another typed line follows, so only one cursor is ever visible."""
    stops = font.advances(text, size)
    w, n = stops[-1], len(stops)
    dur = n / cps
    top, h = y - size * 0.95, size * 1.3
    cid, mid, cur = a.uid("c"), a.uid("m"), a.uid("k")
    frames = "".join(f"{100 * (i + 1) / n:.2f}%{{transform:translateX({sx:.1f}px)}}" for i, sx in enumerate(stops[:-1]))
    end = w + 3
    a.css.append(f".{mid}{{transform:translateX({end:.1f}px);animation:{mid} {dur:.2f}s steps(1,end) {start:.2f}s both}}"
                 f"@keyframes {mid}{{0%{{transform:translateX(0)}}{frames}100%{{transform:translateX({end:.1f}px)}}}}"
                 f".{cur}{{opacity:0;animation:on {dur:.2f}s linear {start:.2f}s"
                 + (f",blink .9s steps(1,end) {start + dur:.2f}s 4" if blink else "") + "}")
    a.els += [f'<clipPath id="{cid}"><rect x="{x - 1:.1f}" y="{top:.1f}" width="{w + size * 0.4:.1f}" height="{h:.1f}"/></clipPath>',
              font.path(text, x, y, size, color),
              f'<g clip-path="url(#{cid})"><g class="{mid}">'
              f'<rect x="{x - 1:.1f}" y="{top:.1f}" width="{w + size * 0.5:.1f}" height="{h:.1f}" fill="{t["bg"]}"/>'
              f'<rect class="{cur}" x="{x:.1f}" y="{y - size * 0.8:.1f}" width="{max(2, size * 0.08):.1f}" height="{size * 0.95:.1f}" fill="{ACCENT}"/>'
              f'</g></g>']
    return start + dur


def faded(a, el, start):
    """Fade an element in once (resting state: visible)."""
    c = a.uid("f")
    a.css.append(f".{c}{{animation:rise .7s ease-out {start:.2f}s backwards}}")
    a.els.append(f'<g class="{c}">{el}</g>')


def packet(a, p, q, s, e, col, r, cycle):
    """A dot that travels from p to q between s% and e% of each cycle (hidden at rest)."""
    c = a.uid("p")
    dx, dy = q[0] - p[0], q[1] - p[1]
    a.css.append(f".{c}{{opacity:0;animation:{c} {cycle}s ease-in-out infinite}}"
                 f"@keyframes {c}{{0%,{s}%{{opacity:0;transform:translate(0,0)}}{s + 1}%,{e - 1}%{{opacity:1}}"
                 f"{e}%,100%{{opacity:0;transform:translate({dx:.1f}px,{dy:.1f}px)}}}}")
    return f'<circle class="{c}" cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{col}"/>'


def graph(a, cx, cy, k, t, sw=1.5, cycle=8):
    """Orchestrator wired to buyer, two sellers and an auditor. Loop: orchestrator dispatches,
    agents reply, the auditor checks both sellers and flags the one that overstated (orange)."""
    nodes = [(-92, -58), (78, -84), (-70, 86), (100, 58)]  # buyer, seller (liar), seller, auditor
    hub = (cx, cy)
    buyer, liar, seller, aud = [(cx + x * k, cy + y * k) for x, y in nodes]
    line = lambda p, q, extra="": (f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" '
                                   f'stroke-width="{sw:.2f}" {extra}/>')
    dash = f'stroke-dasharray="{3 * k:.1f} {5 * k:.1f}"'
    a.els += [line(hub, p, f'stroke="{t["edge"]}"') for p in (buyer, liar, seller, aud)]
    a.els += [line(aud, p, f'stroke="{t["edge"]}" {dash} class="march"') for p in (liar, seller)]
    check = a.uid("h")  # the auditor's line to the liar turns orange while it checks
    a.els.append(line(aud, liar, f'stroke="{ACCENT}" {dash} class="march {check}"'))
    a.css.append(f".march{{animation:march 1.2s linear infinite}}@keyframes march{{to{{stroke-dashoffset:{-8 * k:.1f}px}}}}"
                 f".{check}{{opacity:0;animation:march 1.2s linear infinite,{check} {cycle}s linear infinite}}"
                 f"@keyframes {check}{{0%,50%{{opacity:0}}54%,86%{{opacity:1}}92%,100%{{opacity:0}}}}")

    # (from, to, start %, end %, colour): messages travelling along the wires
    msgs = [(hub, buyer, 4, 16, t["node"]), (hub, liar, 7, 19, t["node"]), (hub, seller, 10, 22, t["node"]),
            (liar, hub, 26, 38, t["node"]), (seller, hub, 29, 41, t["node"]), (buyer, hub, 32, 44, t["node"]),
            (aud, seller, 46, 58, t["node"]), (aud, liar, 52, 64, ACCENT)]
    a.els += [packet(a, p, q, s, e, col, 4.5 * k, cycle) for p, q, s, e, col in msgs]

    a.els += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{11 * k:.1f}" fill="{t["bg"]}" stroke="{t["node"]}" '
              f'stroke-width="{sw * 4 / 3:.2f}"/>' for x, y in (buyer, liar, seller, aud)]
    flag, pulse = a.uid("r"), a.uid("u")
    a.els += [f'<circle class="ring {flag}" cx="{liar[0]:.1f}" cy="{liar[1]:.1f}" r="{19 * k:.1f}" fill="none" '
              f'stroke="{ACCENT}" stroke-width="{sw * 4 / 3:.2f}"/>',
              f'<circle class="ring {pulse}" cx="{cx:.1f}" cy="{cy:.1f}" r="{17 * k:.1f}" fill="none" '
              f'stroke="{ACCENT}" stroke-width="{sw:.2f}"/>',
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{17 * k:.1f}" fill="{ACCENT}"/>']
    a.css.append(".ring{transform-box:fill-box;transform-origin:center}"
                 f".{flag}{{opacity:0;animation:{flag} {cycle}s ease-out infinite}}"
                 f"@keyframes {flag}{{0%,62%{{opacity:0;transform:scale(.5)}}66%{{opacity:1;transform:scale(1)}}"
                 f"86%{{opacity:1;transform:scale(1)}}94%,100%{{opacity:0;transform:scale(1)}}}}"
                 f".{pulse}{{opacity:0;animation:{pulse} {cycle / 2}s ease-out infinite}}"
                 f"@keyframes {pulse}{{0%{{opacity:.7;transform:scale(1)}}60%,100%{{opacity:0;transform:scale(2)}}}}")


def card(w, h, t, a):
    a.css.insert(0, "@keyframes on{from,to{opacity:1}}@keyframes blink{0%{opacity:1}50%{opacity:0}}"
                    "@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{NAME}. {LINE1} {LINE2}">{a.style()}'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            + "".join(a.els) + "</svg>\n")


def desktop(t):
    a, x = Anim(), 72
    graph(a, 1030, 178, 1.05, t)
    faded(a, SEMI.path(NAME, x, 132, 68, t["name"]), 0)
    done = typed(a, MED, LINE1, x, 200, 30, t["strong"], t, start=0.5)
    faded(a, REG.path(LINE2, x, 240, 23, t["muted"]), done + 0.1)
    faded(a, MONO.path(TAGS, x, 300, 18, t["mono"]), done + 0.5)
    return card(1200, 360, t, a)


def mobile(t):
    a, x = Anim(), 40
    graph(a, 544, 104, 0.62, t, sw=1.8)
    faded(a, SEMI.path(NAME, x, 150, 58, t["name"]), 0)
    done = typed(a, MED, "I build AI agents and the", x, 232, 36, t["strong"], t, start=0.5, blink=False)
    done = typed(a, MED, "orchestration behind them.", x, 276, 36, t["strong"], t, start=done)
    faded(a, REG.path("Who does what, which rules they follow,", x, 336, 28, t["muted"]), done + 0.1)
    faded(a, REG.path("and how their work gets checked.", x, 374, 28, t["muted"]), done + 0.2)
    faded(a, MONO.path(TAGS, x, 444, 24, t["mono"]), done + 0.5)
    return card(640, 500, t, a)


if __name__ == "__main__":
    (HERE / "assets").mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        for kind, build in (("desktop", desktop), ("mobile", mobile)):
            (HERE / "assets" / f"card-{kind}-{theme}.svg").write_text(build(t))
    print("desktop line2 ends at", round(72 + REG.width(LINE2, 23)), "(diagram starts ~920)")
    print("mobile tags end at", round(40 + MONO.width(TAGS, 24)), "(card is 640)")
