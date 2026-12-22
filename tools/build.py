"""Generate the profile SVGs in ../assets.

Text is converted to outlines, so the images look the same on every device and
Arabic is always joined correctly. Needs: fonttools, hb-shape, and the Red Hat
and Vazirmatn fonts. Run: python3 tools/build.py
"""
import json
import math
import random
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
CACHE = Path(tempfile.mkdtemp())

PETROL, PANEL, LINE = "#071A1D", "#0D2A2E", "#24484C"
IVORY, MUTED = "#F2EBDD", "#A9BDB8"
TEAL, AMBER = "#4FB8A8", "#FFB000"

REDHAT = Path("/usr/share/fonts/redhat")
VAZIR = Path("/usr/share/fonts/vazirmatn-vf-fonts/Vazirmatn[wght].ttf")
FONTS = {
    "display": REDHAT / "RedHatDisplay-Bold.otf",
    "text": REDHAT / "RedHatText-Regular.otf",
    "medium": REDHAT / "RedHatText-Medium.otf",
    "arabic": VAZIR,
    "arabic-text": VAZIR,
}
ARABIC_WEIGHT = {"arabic": 650, "arabic-text": 400}


@lru_cache
def load_font(role):
    path = FONTS[role]
    font = TTFont(path)
    if "fvar" in font:
        font = instantiateVariableFont(font, {"wght": ARABIC_WEIGHT[role]})
        path = CACHE / f"{role}.ttf"
        font.save(path)
    return path, font, font.getGlyphSet()


def text(content, x, y, size, fill=IVORY, role="text", anchor="start", attrs=""):
    """Return (svg path, width) for one line of text."""
    path, font, glyphs = load_font(role)
    shaped = json.loads(subprocess.run(
        ["hb-shape", "--output-format=json", "--no-glyph-names", str(path), content],
        check=True, capture_output=True, text=True).stdout)
    scale = size / font["head"].unitsPerEm
    width = sum(g["ax"] for g in shaped) * scale
    cursor = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for g in shaped:
        if g["g"] == 0:
            raise ValueError(f"{role} font has no glyph for part of {content!r}")
        offset = (cursor + g["dx"] * scale, y - g["dy"] * scale)
        glyphs[font.getGlyphName(g["g"])].draw(
            TransformPen(pen, (scale, 0, 0, -scale, *offset)))
        cursor += g["ax"] * scale
    return f'<path {attrs} fill="{fill}" d="{pen.getCommands()}"/>', width


def label(*args, **kwargs):
    return text(*args, **kwargs)[0]


def save(name, width, height, title, body, css="", radius=16):
    motion = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    (ASSETS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">'
        f'<title id="t">{title}</title>{motion}'
        f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>'
        f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="{PETROL}"/>{body}</g></svg>\n',
        encoding="utf-8")


def boundary(y):
    return 575 + 0.00075 * (y - 460) ** 2


def header():
    rng = random.Random(11)
    w, h = 840, 476
    curve = " ".join(f"L{boundary(y):.1f} {y}" for y in range(0, h + 10, 10))[1:]
    right, left = f"M{curve}L{w} {h}V0Z", f"M{curve}L0 {h}V0Z"

    flows = []
    for y in (270, 288, 306, 370, 388, 406):
        for i in range(8):
            pos = (i + rng.uniform(0.1, 0.75)) / 8
            packets = "".join(
                f'<rect x="{k * 13}" y="{y - 2.5}" width="{rng.choice((5, 9))}" height="6" rx="3"/>'
                for k in range(rng.randint(1, 4)))
            flows.append(
                f'<g class="flow" style="transform:translateX({pos * 920 - 60:.0f}px);'
                f'animation-delay:-{pos * 14:.2f}s">{packets}</g>')
    flows = "".join(flows)

    attack_y, false_y = 338, 440
    attack_x, false_x = boundary(attack_y) - 16, boundary(false_y) - 16
    body = (
        f'<clipPath id="l"><path d="{left}"/></clipPath><clipPath id="r"><path d="{right}"/></clipPath>'
        f'<path d="{right}" fill="{PANEL}"/>'
        f'<g clip-path="url(#l)" fill="{IVORY}" opacity=".6">{flows}</g>'
        f'<g clip-path="url(#r)" fill="{TEAL}">{flows}</g>'
        f'<path d="M{curve}" fill="none" stroke="{IVORY}" stroke-width="3"/>'
        f'<g class="attack" style="transform:translateX({attack_x:.0f}px)">'
        f'<circle class="ring" cy="{attack_y}" r="9" fill="none" stroke="{AMBER}" stroke-width="2.5"/>'
        f'<circle class="core" cy="{attack_y}" r="8" fill="{AMBER}"/></g>'
        + label("attack, stopped", attack_x - 34, attack_y + 8, 26, AMBER, "medium", "end", 'class="attack-label"')
        + f'<circle class="false" style="transform:translateX({false_x:.0f}px)" cy="{false_y}" r="8" opacity="0"/>'
        + label("false alarm, cleared", false_x - 34, false_y + 8, 26, TEAL, "medium", "end", 'class="false-label" opacity="0"')
        + label("Ahmed Ihsan Ali", 44, 86, 70, role="display")
        + label("أحمد إحسان علي", 46, 142, 40, TEAL, "arabic")
        + label("I build software that watches,", 46, 198, 27)
        + label("and I publish where it fails.", 46, 230, 27))
    css = f"""
.flow{{animation:flow 14s linear infinite}}
@keyframes flow{{from{{transform:translateX(-60px)}}to{{transform:translateX(860px)}}}}
.attack,.core,.ring,.attack-label,.false,.false-label{{animation-duration:12s;animation-delay:-2s;animation-timing-function:linear;animation-iteration-count:infinite}}
.attack{{animation-name:attack}}.core{{animation-name:core}}.ring{{animation-name:ring;transform-box:fill-box;transform-origin:center}}
.attack-label{{animation-name:attack-label}}.false{{animation-name:false}}.false-label{{animation-name:false-label}}
@keyframes attack{{0%{{transform:translateX(-30px);opacity:1}}34%,58%{{transform:translateX({attack_x:.0f}px);opacity:1}}62%,100%{{transform:translateX({attack_x:.0f}px);opacity:0}}}}
@keyframes core{{0%,33%{{fill:{IVORY}}}35%,100%{{fill:{AMBER}}}}}
@keyframes ring{{0%,34%{{transform:scale(1);opacity:0}}35%{{transform:scale(1);opacity:1}}44%{{transform:scale(3);opacity:0}}45%{{transform:scale(1);opacity:1}}54%,100%{{transform:scale(3);opacity:0}}}}
@keyframes attack-label{{0%,34%{{opacity:0}}37%,58%{{opacity:1}}62%,100%{{opacity:0}}}}
@keyframes false{{0%,30%{{transform:translateX(-30px);fill:{IVORY};opacity:1}}65%{{transform:translateX({false_x:.0f}px);fill:{IVORY};opacity:1}}67%,71%{{transform:translateX({false_x:.0f}px);fill:{AMBER};opacity:1}}74%,84%{{transform:translateX({false_x:.0f}px);fill:{TEAL};opacity:1}}100%{{transform:translateX(870px);fill:{TEAL};opacity:1}}}}
@keyframes false-label{{0%,72%{{opacity:0}}75%,86%{{opacity:1}}90%,100%{{opacity:0}}}}
"""
    save("header", w, h, "Ahmed Ihsan Ali. I build software that watches, and I publish where it fails. "
         "Animation: network flows cross a decision boundary, an attack is stopped and a false alarm is cleared.", body, css)


def panel(slug, name, headline, facts, fails, art, css, alt):
    """A project panel: claim on the left, picture on the right, limits underneath."""
    body = (f'<rect x="440" width="400" height="340" fill="{PANEL}"/>'
            f'<rect y="340" width="840" height="136" fill="{LINE}" opacity=".45"/>'
            + label(name, 40, 58, 26, TEAL, "medium")
            + "".join(label(t, 40, 110 + i * 44, 39, role="display") for i, t in enumerate(headline))
            + "".join(label(t, 40, 214 + i * 34, 25) for i, t in enumerate(facts))
            + label("Where it fails", 40, 380, 25, AMBER, "medium")
            + "".join(label(t, 40, 416 + i * 33, 25) for i, t in enumerate(fails)) + art)
    save(slug, 840, 476, alt, body, css)


def network():
    dots = "".join(f'<circle class="d" style="animation-delay:{i * .15 - 9:.2f}s" cx="{486 + i % 10 * 34}" '
                   f'cy="{232 + i // 10 * 36}" r="11"/>' for i in range(20))
    caught = 330 * 6999 / 7018
    art = (label("7,018 attack flows", 474, 76, 25, role="medium")
           + f'<rect x="474" y="94" width="330" height="30" rx="4" fill="{AMBER}"/>'
           f'<rect x="474" y="94" width="{caught:.1f}" height="30" rx="4" fill="{TEAL}"/>'
           + label("20 normal sessions", 474, 196, 25, role="medium") + f'<g fill="{AMBER}">{dots}</g>')
    panel("network", "mini-NIDS", ["It watches", "the network"],
          ["Caught 6,999 of 7,018", "attack flows in one live", "test on local traffic."],
          ["It also flagged all 20 normal sessions in that test,", "and later missed most bare port probes."],
          art, f"@keyframes d{{0%,6%{{fill:{IVORY}}}10%,92%{{fill:{AMBER}}}100%{{fill:{IVORY}}}}}.d{{animation:d 9s linear infinite}}",
          "mini-NIDS watches the network. It caught 6,999 of 7,018 attack flows in one live local test. "
          "Where it fails: it also flagged all 20 normal sessions, and later missed most bare port probes.")


def containers():
    rows = ""
    for y, name, beats in ((84, "web", (0, 14, 28)), (174, "db", (0, 40)), (264, "cache", (0, 22))):
        rows += label(name, 474, y + 8, 25, role="medium")
        ticks = "".join(f'<rect x="{562 + c * 62 + b}" y="{y - 18}" width="6" height="36" rx="3"/>'
                        for c in range(4) for b in beats)
        rows += f'<path d="M556 {y + 30}H808" stroke="{LINE}" stroke-width="3"/><g fill="{TEAL}">{ticks}</g>'
    art = (rows + f'<g class="odd"><rect x="767" y="146" width="10" height="56" rx="4" fill="{AMBER}"/>'
           f'<circle cx="772" cy="174" r="38" fill="none" stroke="{AMBER}" stroke-width="3"/></g>'
           f'<rect class="head" x="556" y="44" width="3" height="256" fill="{IVORY}" style="transform:translateX(250px)"/>')
    panel("containers", "mini-HIDS", ["It watches", "containers"],
          ["Learns what each one does", "for 72 hours, then alerts", "on anything new."],
          ["It is young. The false-alarm rate is still being", "measured, so there is no number to quote yet."],
          art, "@keyframes head{0%{transform:translateX(0)}70%,100%{transform:translateX(250px)}}"
          "@keyframes odd{0%,60%{opacity:0}63%,95%{opacity:1}100%{opacity:0}}"
          ".head{animation:head 9s linear infinite}.odd{animation:odd 9s linear infinite}",
          "mini-HIDS watches containers. It learns what each one does for 72 hours, then alerts on anything new. "
          "Where it fails: it is young and its false-alarm rate is still being measured.")


def sky():
    def at(t):
        a = t * 2 * math.pi
        return 640 + 125 * math.sin(a), 170 + 82 * math.sin(2 * a)

    steps, css, marks = 40, "", ""
    drone = (f'<g stroke="{IVORY}" stroke-width="4" stroke-linecap="round"><path d="M-15-9L15 9M-15 9L15-9"/>'
             f'<path d="M-23-10H-7M7-10H23M-23 8H-7M7 8H23" stroke-width="3"/></g>'
             f'<path d="M-36-16V-28H-24M24-28H36V-16M36 16V28H24M-24 28H-36V16" fill="none" stroke="{AMBER}" stroke-width="4"/>')
    ahead = [(i * .025, f'<circle r="3.5" fill="{IVORY}"/>') for i in (2, 3)]
    ahead.append((.1, f'<circle r="24" fill="none" stroke="{IVORY}" stroke-width="3" stroke-dasharray="7 6"/>'))
    for i, (lead, shape) in enumerate([(0, drone), *ahead]):
        frames = "".join("{:.1f}%{{transform:translate({:.1f}px,{:.1f}px)}}".format(k / steps * 100, *at(k / steps + lead))
                         for k in range(steps + 1))
        css += f"@keyframes p{i}{{{frames}}}.p{i}{{animation:p{i} 14s linear infinite}}"
        marks += '<g class="p{}" style="transform:translate({:.1f}px,{:.1f}px)">{}</g>'.format(i, *at(.06 + lead), shape)
    trail = "M" + "L".join("{:.1f} {:.1f}".format(*at(k / 80)) for k in range(81))
    art = f'<path d="{trail}" fill="none" stroke="{LINE}" stroke-width="3"/>{marks}'
    panel("sky", "Drone tracking", ["It watches", "the sky"],
          ["Aims where a drone is going.", "Half a second ahead, it is", "off by 8.6 pixels (median)."],
          ["With no drone in view, it still follows something in", "8% of frames on one clip and 33% on another."],
          art, css, "Drone tracking watches the sky and aims where a drone is going, with a median error of 8.6 pixels half a second ahead. "
          "Where it fails: with no drone in view it still follows something in 8 percent of frames on one clip and 33 percent on another.")


def screen():
    art = (f'<rect x="474" y="42" width="332" height="256" rx="12" fill="{PETROL}" stroke="{LINE}" stroke-width="3"/>'
           f'<path d="M474 82H806" stroke="{LINE}" stroke-width="3"/>'
           f'<g fill="{LINE}"><rect x="500" y="106" width="200" height="12" rx="4"/><rect x="500" y="130" width="150" height="12" rx="4"/></g>'
           f'<rect class="btn" x="664" y="232" width="116" height="42" rx="6" fill="{LINE}"/>'
           f'<rect class="ask" x="654" y="222" width="136" height="62" rx="12" fill="none" stroke="{AMBER}" stroke-width="4"/>'
           f'<g class="ask"><rect x="498" y="160" width="232" height="46" rx="8" fill="{IVORY}"/>'
           + label("Allow this click?", 614, 191, 25, PETROL, "medium", "middle")
           + f'</g><path class="cur" style="transform:translate(722px,250px)" d="M0 0V30L8 23L14 36L20 33L14 21H24Z" fill="{IVORY}" stroke="{PETROL}" stroke-width="2"/>')
    panel("screen", "deskpilot", ["It watches my", "screen, and asks"],
          ["A desktop assistant on local", "models. Every click needs", "my approval first."],
          ["If the goal text is visible on screen, it tends to", "click that. The approval step catches it."],
          art, "@keyframes cur{0%{transform:translate(520px,110px)}22%,100%{transform:translate(722px,250px)}}"
          "@keyframes ask{0%,24%{opacity:0}28%,58%{opacity:1}62%,100%{opacity:0}}"
          f"@keyframes btn{{0%,62%{{fill:{LINE}}}65%,92%{{fill:{TEAL}}}100%{{fill:{LINE}}}}}"
          ".cur{animation:cur 9s ease-in-out infinite}.ask{animation:ask 9s linear infinite}.btn{animation:btn 9s linear infinite}",
          "deskpilot watches my screen and asks. It is a desktop assistant on local models, and every click needs my approval first. "
          "Where it fails: if the goal text is visible on screen it tends to click that, and the approval step catches it.")


def magazine():
    stories = "".join(
        f'<g class="n" style="animation-delay:{i * .5 - 10:.1f}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}"/>'
        f'<rect x="{x + w - w * .9:.0f}" y="{y + h + 10}" width="{w * .9:.0f}" height="8" rx="3" fill="{LINE}"/>'
        f'<rect x="{x + w - w * .6:.0f}" y="{y + h + 26}" width="{w * .6:.0f}" height="8" rx="3" fill="{LINE}"/></g>'
        for i, (x, y, w, h, fill) in enumerate(((196, 96, 130, 76, TEAL), (54, 96, 122, 76, LINE), (196, 230, 130, 40, LINE), (54, 230, 122, 40, LINE))))
    lines = (("تجمع أخبار التقنية من مصادر مفتوحة", 226), ("وتترجمها إلى العربية، ثم تنشر", 266), ("نحو ثمانين خبرًا في كل عدد.", 306))
    body = (f'<rect width="380" height="350" fill="{PANEL}"/><rect x="34" y="34" width="312" height="350" rx="8" fill="{PETROL}"/>'
            f'<rect x="54" y="54" width="272" height="22" rx="4" fill="{IVORY}"/>{stories}'
            + label("NTech", 800, 58, 26, TEAL, "medium", "end")
            + label("مجلة تقنية عربية", 800, 116, 40, IVORY, "arabic", "end")
            + label("تبني نفسها كل ثلاث ساعات", 800, 170, 34, IVORY, "arabic", "end")
            + "".join(label(t, 800, y, 25, IVORY, "arabic-text", "end") for t, y in lines))
    save("magazine", 840, 350, "NTech: an Arabic technology magazine that rebuilds itself every three hours. It collects technology news "
         "from open sources, translates it into Arabic and publishes about eighty stories per issue.", body,
         "@keyframes n{0%{opacity:0;transform:translateX(24px)}6%,92%{opacity:1;transform:none}100%{opacity:0;transform:none}}.n{animation:n 10s ease-out infinite}")


def path():
    stops = (("2018", "Arduino", "and ESP"), ("2019", "Web apps", "and vision"), ("2020", "Data", "analysis"),
             ("2023", "SIEM", "and ELK"), ("2025", "Network", "ML"))
    xs = [100 + i * 160 for i in range(5)]
    body = (label("How I got here", 40, 62, 36, role="display") + f'<path d="M{xs[0]} 124H{xs[-1]}" stroke="{LINE}" stroke-width="4"/>'
            + "".join(f'<circle cx="{x}" cy="124" r="10" fill="{TEAL}"/>' + label(y, x, 180, 32, role="display", anchor="middle")
                      + label(a, x, 218, 25, MUTED, anchor="middle") + label(b, x, 250, 25, MUTED, anchor="middle")
                      for x, (y, a, b) in zip(xs, stops))
            + f'<circle class="go" cy="124" r="6" fill="{IVORY}" style="transform:translateX({xs[-1]}px)"/>')
    save("path", 840, 286, "How I got here: 2018 Arduino and ESP prototypes, 2019 web apps and computer vision, 2020 data analysis, "
         "2023 SIEM and ELK, 2025 machine learning for network security.", body,
         f"@keyframes go{{0%{{transform:translateX({xs[0]}px)}}70%,100%{{transform:translateX({xs[-1]}px)}}}}.go{{animation:go 9s ease-in-out infinite}}")


def links():
    for name in ("Portfolio", "LinkedIn", "Kaggle", "Email"):
        save(f"link-{name.lower()}", 200, 68, name,
             f'<rect y="63" width="200" height="5" fill="{TEAL}"/>' + label(name, 100, 43, 30, role="medium", anchor="middle"), radius=10)


if __name__ == "__main__":
    for build in (header, network, containers, sky, screen, magazine, path, links):
        build()
