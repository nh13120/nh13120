"""Build the four header-card SVGs (desktop/mobile x dark/light) into assets/.

All text is converted to outlined paths, so the SVGs load no fonts or files.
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

    def width(self, text, size):
        return sum(g[1] for g in self.shape(text)) * size / self.upem

    def path(self, text, x, y, size, color):
        s = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        cx = 0
        for name, adv, dx, dy in self.shape(text):
            self.glyphs[name].draw(TransformPen(pen, (s, 0, 0, -s, x + (cx + dx) * s, y - dy * s)))
            cx += adv
        return f'<path fill="{color}" d="{pen.getCommands()}"/>'


SEMI, MED, REG, MONO = (Font(f) for f in
                        ("Geist-SemiBold.ttf", "Geist-Medium.ttf", "Geist-Regular.ttf", "GeistMono-Regular.ttf"))


def diagram(cx, cy, k, t, sw=1.5):
    """Orchestrator (accent, filled) wired to four outlined agents; dashed = the auditor's checks."""
    nodes = [(-92, -58), (78, -84), (-70, 86), (100, 58)]  # buyer, seller, seller, auditor
    p = [(cx + x * k, cy + y * k) for x, y in nodes]
    out = [f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["edge"]}" stroke-width="{sw:.2f}"/>'
           for x, y in p]
    ax, ay = p[3]
    out += [f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["edge"]}" '
            f'stroke-width="{sw:.2f}" stroke-dasharray="{3 * k:.1f} {5 * k:.1f}"/>' for x, y in (p[1], p[2])]
    out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{11 * k:.1f}" fill="{t["bg"]}" stroke="{t["node"]}" '
            f'stroke-width="{sw * 4 / 3:.2f}"/>' for x, y in p]
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{17 * k:.1f}" fill="{ACCENT}"/>')
    return out


def card(w, h, t, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{NAME}. {LINE1} {LINE2}">'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            + "".join(body) + "</svg>\n")


def desktop(t):
    x = 72
    body = [SEMI.path(NAME, x, 132, 68, t["name"]),
            MED.path(LINE1, x, 200, 30, t["strong"]),
            REG.path(LINE2, x, 240, 23, t["muted"]),
            MONO.path(TAGS, x, 300, 18, t["mono"])]
    return card(1200, 360, t, body + diagram(1030, 178, 1.05, t))


def mobile(t):
    x = 40
    body = [SEMI.path(NAME, x, 150, 58, t["name"]),
            MED.path("I build AI agents and the", x, 232, 36, t["strong"]),
            MED.path("orchestration behind them.", x, 276, 36, t["strong"]),
            REG.path("Who does what, which rules they follow,", x, 336, 28, t["muted"]),
            REG.path("and how their work gets checked.", x, 374, 28, t["muted"]),
            MONO.path(TAGS, x, 444, 24, t["mono"])]
    return card(640, 500, t, body + diagram(544, 104, 0.62, t, sw=1.8))


if __name__ == "__main__":
    (HERE / "assets").mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        for kind, build in (("desktop", desktop), ("mobile", mobile)):
            (HERE / "assets" / f"card-{kind}-{theme}.svg").write_text(build(t))
    # widths, to check nothing runs into the diagram or off the card
    print("desktop line2 ends at", round(72 + REG.width(LINE2, 23)), "(diagram starts ~920)")
    print("desktop line1 ends at", round(72 + MED.width(LINE1, 30)))
    print("mobile widest line ends at", round(40 + max(REG.width("Who does what, which rules they follow,", 28),
                                                        MED.width("orchestration behind them.", 36))), "(card is 640)")
    print("mobile name ends at", round(40 + SEMI.width(NAME, 58)), "(diagram starts ~490)")
