"""Build one animated diagram per featured project (light + dark) into assets/.

Same rules as the header card: text as paths, CSS motion only, resting state = finished diagram.
Canvas is 640x240; the README shows it at up to 600px wide.
Run: .venv/bin/python build_projects.py
"""
from build_card import ACCENT, HERE, MED, MONO, SEMI, THEMES, Anim, packet

W, H = 640, 240


def text(font, s, x, y, size, color, anchor="start"):
    size *= 1.2  # sized for phones, where the 640px canvas shows at ~360px
    if anchor != "start":
        x -= font.width(s, size) / (2 if anchor == "middle" else 1)
    if x < 12 or x + font.width(s, size) > W - 12:
        print(f"WARNING: '{s}' spans {x:.0f} to {x + font.width(s, size):.0f}, outside the 12px margin")
    return font.path(s, x, y, size, color)


def loop(a, el, frames, cycle, base="", ease="ease-in-out"):
    """Wrap el in a group that plays `frames` every cycle. `base` is the resting (reduced-motion) style."""
    c = a.uid("x")
    a.css.append(f".{c}{{{base}animation:{c} {cycle}s {ease} infinite}}@keyframes {c}{{{frames}}}")
    return f'<g class="{c}">{el}</g>'


def appear(a, el, s, cycle):
    """Hidden until s% of the cycle, then visible (visible at rest)."""
    return loop(a, el, f"0%,{s}%{{opacity:0}}{s + 2}%,100%{{opacity:1}}", cycle)


def scene(a, els, cycle):
    """Dynamic layer: fades out at the end of each cycle so the reset is invisible."""
    return loop(a, "".join(els), "0%{opacity:0}3%,92%{opacity:1}97%,100%{opacity:0}", cycle)


def node(x, y, r, t, sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["bg"]}" stroke="{t["node"]}" stroke-width="{sw}"/>'


def ring(a, x, y, r, s, cycle):
    el = f'<circle class="ring" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ACCENT}" stroke-width="2.5"/>'
    return loop(a, el, f"0%,{s}%{{opacity:0;transform:scale(.5)}}{s + 4}%,100%{{opacity:1;transform:scale(1)}}",
                cycle, "transform-box:fill-box;transform-origin:center;")


def line(p, q, color, sw=1.5, extra=""):
    return f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{color}" stroke-width="{sw}" {extra}/>'


def panel(t, a, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{label}">{a.style()}'
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            + "".join(a.els) + "</svg>\n")


def gridpact(t, C=10):
    """Agents record trades on a shared ledger; the auditor reads it and flags the overstating seller."""
    a, ny = Anim(), 62
    agents = [("Buyer", 90), ("Seller", 240), ("Seller", 390), ("Auditor", 550)]
    for name, x in agents:
        a.els += [node(x, ny, 14, t), text(MED, name, x, 104, 20, t["strong"], "middle")]
    a.els.append(text(MONO, "shared ledger · rules enforced in code", 64, 222, 16, t["mono"]))
    bx, by = [90 + i * 74 for i in range(5)], 156
    src = [90, 240, 390, 90, 390]  # who recorded each trade; block 2 is the overstating seller's
    dyn = []
    for i, (x, s) in enumerate(zip(bx, src)):
        start = 2 + i * 9
        dyn.append(packet(a, (s, ny + 16), (x, by), start, start + 7, t["node"], 4.5, C))
        link = line((x - 48, by + 14), (x - 26, by + 14), t["edge"]) if i else ""
        dyn.append(appear(a, link + f'<rect x="{x - 26}" y="{by}" width="52" height="28" rx="5" fill="{t["bg"]}" '
                                    f'stroke="{t["node"]}" stroke-width="1.5"/>', start + 7, C))
    dyn.append(packet(a, (550, ny + 16), (238, by), 50, 60, ACCENT, 5, C))
    dyn.append(appear(a, f'<rect x="{238 - 26}" y="{by}" width="52" height="28" rx="5" fill="none" '
                         f'stroke="{ACCENT}" stroke-width="2.5"/>', 60, C))
    dyn.append(ring(a, 390, ny, 22, 63, C))
    dyn.append(appear(a, text(MONO, "overstated", 390, 132, 16, ACCENT, "middle"), 66, C))
    a.els.append(scene(a, dyn, C))
    return panel(t, a, "GridPact diagram: a buyer, two sellers and an auditor agent record trades on a shared ledger "
                       "with rules enforced in code. The auditor reads the ledger and flags the seller that overstated its capacity.")


def sandbox(t, C=9):
    """The same shopper question goes to four assistants twice (site only / site + product data); an AI judge grades."""
    a = Anim()
    q = (64, 92)
    models = ["Claude", "GPT", "Gemini", "Perplexity"]
    ys = [42, 92, 142, 192]
    judge = (530, 117)
    a.els += [line((q[0] + 16, q[1]), (200, y), t["edge"]) for y in ys]
    a.els += [line((350, y), (460, judge[1]), t["edge"]) for y in ys]
    dyn = []
    for i, y in enumerate(ys):
        s = 4 + i * 3
        dyn += [packet(a, (q[0] + 16, q[1]), (200, y), s, s + 12, t["node"], 4.5, C),
                packet(a, (q[0] + 16, q[1]), (200, y), s + 6, s + 18, ACCENT, 4.5, C),
                packet(a, (350, y), (460, judge[1]), s + 34, s + 46, t["node"], 4.5, C),
                packet(a, (350, y), (460, judge[1]), s + 40, s + 52, ACCENT, 4.5, C)]
    a.els.append(scene(a, dyn, C))  # before the pills, so packets slide under them
    a.els += [node(*q, 16, t), text(MED, "Shopper", q[0], 136, 18, t["strong"], "middle"),
              text(MED, "question", q[0], 162, 18, t["strong"], "middle")]
    for y, name in zip(ys, models):
        a.els += [f'<rect x="200" y="{y - 17}" width="150" height="34" rx="17" fill="{t["bg"]}" '
                  f'stroke="{t["node"]}" stroke-width="1.5"/>', text(MED, name, 275, y + 6, 18, t["strong"], "middle")]
    a.els += [f'<rect x="460" y="{judge[1] - 20}" width="140" height="40" rx="20" fill="{t["bg"]}" '
              f'stroke="{t["node"]}" stroke-width="2"/>', text(MED, "AI judge", judge[0], judge[1] + 6, 18, t["strong"], "middle"),
              loop(a, f'<rect class="ring" x="456" y="{judge[1] - 24}" width="148" height="48" rx="24" fill="none" '
                      f'stroke="{ACCENT}" stroke-width="2"/>',
                   "0%,66%{opacity:0}72%,86%{opacity:1}94%,100%{opacity:0}", C, "opacity:0;")]
    a.els += [f'<circle cx="32" cy="197" r="5" fill="{t["node"]}"/>', text(MONO, "site only", 44, 202, 15, t["mono"]),
              f'<circle cx="32" cy="221" r="5" fill="{ACCENT}"/>', text(MONO, "+ product data", 44, 226, 15, t["mono"])]
    return panel(t, a, "Unstructrd Sandbox diagram: the same shopper question goes to Claude, GPT, Gemini and Perplexity, "
                       "once with the brand's website only and once with structured product data added. An AI judge grades the answers.")


def keystone(t, C=9):
    """A new filing reaches the agent; the quote it cites is checked word for word; one thesis pillar changes status."""
    a = Anim()
    doc = (f'<path d="M36 62 h44 l16 16 v62 h-60 z" fill="{t["bg"]}" stroke="{t["node"]}" stroke-width="1.5"/>'
           f'<path d="M80 62 v16 h16" fill="none" stroke="{t["node"]}" stroke-width="1.5"/>'
           + "".join(f'<rect x="46" y="{y}" width="{w}" height="5" rx="2.5" fill="{t["edge"]}"/>'
                     for y, w in ((90, 40), (102, 34), (114, 40), (126, 26))))
    a.els.append(loop(a, doc, "0%{opacity:0;transform:translateX(-20px)}8%,94%{opacity:1;transform:none}"
                              "100%{opacity:0;transform:none}", C))
    a.els += [text(MED, "SEC filing", 66, 170, 18, t["strong"], "middle"),
              line((100, 100), (154, 100), t["edge"]), line((186, 100), (232, 100), t["edge"]),
              line((420, 100), (462, 114), t["edge"])]
    dyn = [packet(a, (100, 100), (154, 100), 10, 20, t["node"], 4.5, C),
           packet(a, (186, 100), (232, 100), 22, 32, t["node"], 4.5, C),
           packet(a, (420, 100), (462, 114), 58, 68, ACCENT, 4.5, C)]
    a.els.append(scene(a, dyn, C))
    a.els += [node(170, 100, 16, t), text(MED, "Agent", 170, 142, 18, t["strong"], "middle"),
              f'<rect x="232" y="48" width="188" height="104" rx="8" fill="{t["bg"]}" stroke="{t["node"]}" stroke-width="1.5"/>']
    a.els += [f'<rect x="250" y="{y}" width="{w}" height="6" rx="3" fill="{t["edge"]}"/>'
              for y, w in ((66, 150), (82, 128), (98, 140), (114, 150), (130, 96))]
    hl = f'<rect x="250" y="96" width="140" height="10" rx="5" fill="{ACCENT}"/>'
    check = (f'<circle cx="420" cy="48" r="13" fill="{t["bg"]}" stroke="{ACCENT}" stroke-width="2"/>'
             f'<path class="tick" d="M414 48 l4 4 l8 -8" fill="none" stroke="{ACCENT}" stroke-width="2.5" '
             f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="20"/>')
    a.css.append(f".tick{{animation:tick {C}s linear infinite}}@keyframes tick{{0%,50%{{stroke-dashoffset:20}}58%,100%{{stroke-dashoffset:0}}}}")
    a.els += [scene(a, [loop(a, hl, "0%,34%{transform:scaleX(0)}46%,100%{transform:scaleX(1)}", C,
                             "transform-box:fill-box;transform-origin:0 50%;"),
                        appear(a, check, 46, C)], C),
              text(MONO, "quote checked word for word", 326, 182, 15, t["mono"], "middle"),
              text(MONO, "thesis pillars", 464, 54, 15, t["mono"])]
    for y, label in ((84, "on track"), (120, "to review"), (156, "invalidated")):
        a.els += [f'<circle cx="472" cy="{y - 6}" r="6" fill="{t["bg"]}" stroke="{t["node"]}" stroke-width="1.5"/>',
                  text(MED, label, 488, y, 18, t["strong"])]
    a.els.append(scene(a, [appear(a, f'<circle cx="472" cy="114" r="6" fill="{ACCENT}"/>', 68, C),
                           ring(a, 472, 114, 11, 68, C)], C))
    return panel(t, a, "Keystone diagram: a new SEC filing reaches the agent, the quote it cites is checked word for word "
                       "against the filing, and one thesis pillar moves to 'to review'.")


def boston(t, C=9):
    """Inspections re-sort by predicted risk; the top fifth is highlighted; bars compare hit rates."""
    a = Anim()
    widths = [196, 180, 150, 138, 120, 104, 92, 80, 64, 50]  # bar length = predicted risk, sorted
    start_slot = [6, 2, 9, 0, 4, 8, 1, 7, 3, 5]  # where each row sits before ranking
    a.els.append(text(MONO, "inspections, riskiest first", 28, 30, 15, t["mono"]))
    rows = []
    for i, (w, s) in enumerate(zip(widths, start_slot)):
        y = 44 + i * 18
        fill = ACCENT if i < 2 else t["edge"]
        rows.append(loop(a, f'<rect x="28" y="{y}" width="{w}" height="12" rx="6" fill="{fill}"/>',
                         f"0%,6%{{transform:translateY({(s - i) * 18}px)}}34%,100%{{transform:translateY(0)}}", C))
    rows.append(appear(a, text(MONO, "top fifth", 232, 66, 14, ACCENT), 36, C))
    bars = []
    for y, label, pct, col in ((64, "Model's top fifth", 88, ACCENT), (140, "Random order", 59, t["edge"])):
        w = round(2.3 * pct)
        a.els.append(text(MED, label, 340, y, 18, t["strong"]))
        bars += [loop(a, f'<rect x="340" y="{y + 12}" width="{w}" height="22" rx="4" fill="{col}"/>',
                      "0%,38%{transform:scaleX(0)}56%,100%{transform:scaleX(1)}", C,
                      "transform-box:fill-box;transform-origin:0 50%;", "ease-out"),
                 appear(a, text(SEMI, f"{pct}%", 348 + w, y + 31, 22, t["name"]), 56, C)]
    a.els.append(scene(a, rows + bars, C))
    a.els.append(text(MONO, "share failed · past data", 340, 214, 14, t["mono"]))
    return panel(t, a, "Boston inspections diagram: inspections re-sort by predicted risk of failing. On past data, "
                       "88% of the model's top fifth failed, against 59% in random order.")


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for name, build in (("gridpact", gridpact), ("sandbox", sandbox), ("keystone", keystone), ("boston", boston)):
            (HERE / "assets" / f"{name}-{theme}.svg").write_text(build(t))
    print("ok")
