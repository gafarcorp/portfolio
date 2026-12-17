"""Generate the site's original SVG/PNG artwork (favicon, social card, placeholders, project illustrations).

Run:  python scripts/make_images.py
Safe to re-run. It never touches ``static/img/profile.*`` or any project image
you have added yourself in another format (png/jpg/webp), because the site
prefers those over the generated SVGs.
"""
from __future__ import annotations

from pathlib import Path

IMG = Path(__file__).resolve().parent.parent / "static" / "img"
PROJ = IMG / "projects"
PROJ.mkdir(parents=True, exist_ok=True)

TEAL, TEAL_D, TEAL_L = "#0f766e", "#0b5c56", "#4cc9bb"
INK, MUTED, PAPER, LINE = "#15191f", "#566070", "#f4f6f3", "#d5dcd8"


def write(path: Path, text: str) -> None:
    path.write_text(text.strip() + "\n", encoding="utf-8")


def frame(inner: str, w=1280, h=720) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-hidden="true">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#eef5f3"/><stop offset="1" stop-color="#dfece8"/></linearGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#c9d8d3" stroke-width="1"/></pattern>
</defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)" opacity=".6"/>
{inner}
</svg>"""


def box(x, y, w, h, label, fill="#fff", stroke=TEAL, color=INK, size=27, weight=700):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>'
            f'<text x="{x + w / 2}" y="{y + h / 2 + size * .35}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{label}</text>')


def arrow(x1, y1, x2, y2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2 - 10}" y2="{y2}" stroke="{TEAL_D}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M{x2} {y2} l-14 -8 v16 z" fill="{TEAL_D}"/>')


def flow(labels, y=300, accent=None):
    n = len(labels)
    w, gap = 196, 34
    total = n * w + (n - 1) * gap
    x0 = (1280 - total) / 2
    out = []
    for i, label in enumerate(labels):
        x = x0 + i * (w + gap)
        hot = accent is not None and i == accent
        out.append(box(x, y, w, 110, label, fill=TEAL if hot else "#fff", color="#fff" if hot else INK))
        if i < n - 1:
            out.append(arrow(x + w + 4, y + 55, x + w + gap - 4, y + 55))
    return "\n".join(out)


def bars(x, y, values, color=TEAL):
    out = []
    for i, v in enumerate(values):
        h = v * 1.6
        out.append(f'<rect x="{x + i * 46}" y="{y - h}" width="30" height="{h}" rx="6" fill="{color}" opacity="{.45 + i * .08:.2f}"/>')
    out.append(f'<line x1="{x - 10}" y1="{y}" x2="{x + len(values) * 46}" y2="{y}" stroke="{MUTED}" stroke-width="2"/>')
    return "\n".join(out)


def title(text):
    return f'<text x="640" y="150" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="58" font-weight="700" fill="{INK}">{text}</text>'


def sub(text, y=212):
    return f'<text x="640" y="{y}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="30" fill="{MUTED}">{text}</text>'


# ---------------------------------------------------------------- project art
def cve():
    words = "".join(
        f'<rect x="{120 + (i % 4) * 140}" y="{470 + (i // 4) * 44}" width="{90 + (i * 37) % 40}" height="22" rx="11" fill="{TEAL if i in (1, 5, 6) else LINE}"/>'
        for i in range(12))
    levels = "".join(
        box(760 + (i % 2) * 190, 450 + (i // 2) * 84, 170, 66, label, size=24, stroke=color)
        for i, (label, color) in enumerate([("Low", TEAL), ("Medium", TEAL), ("High", TEAL), ("Critical", "#c2410c")]))
    return frame(title("CVE text to severity") + sub("Description in, risk level out") +
                 flow(["NVD data", "TF-IDF / BERT", "4 models", "SHAP"], y=270, accent=1) + words + levels)


def maintenance():
    pts = " ".join(
        f"{100 + i * 28},{500 - (40 * ((i % 7) / 7) + (i * 2 if i > 28 else 0) + (60 if i in (31, 32) else 0))}"
        for i in range(0, 41)
    )
    signal = (
        f'<polyline points="{pts}" fill="none" stroke="{TEAL}" stroke-width="4" stroke-linejoin="round"/>'
        f'<circle cx="{100 + 31 * 28}" cy="{500 - 60 - 35}" r="16" fill="none" stroke="#c2410c" stroke-width="4"/>'
        f'<line x1="100" y1="520" x2="1180" y2="520" stroke="{MUTED}" stroke-width="2"/>'
    )
    steps = flow(["Features", "Anomaly", "XGBoost RUL", "FastAPI"], y=570, accent=2)
    return frame(title("Sensors to remaining life") + sub("Anomaly detection and RUL prediction") + signal + steps)


def mlops():
    return frame(title("From notebook to service") + sub("Track, version, serve, monitor") +
                 flow(["DVC", "MLflow", "FastAPI", "Docker", "EKS"], y=250, accent=1) +
                 box(220, 450, 260, 90, "GitHub Actions") + box(510, 450, 260, 90, "Drift (PSI)") +
                 box(800, 450, 260, 90, "Registry") + arrow(480, 495, 510, 495) + arrow(770, 495, 800, 495))


def tb():
    lungs = (f'<path d="M520 300 C470 330 450 470 480 560 C500 600 560 590 585 540 C610 480 600 340 560 300 Z" fill="#fff" stroke="{TEAL}" stroke-width="4"/>'
             f'<path d="M760 300 C810 330 830 470 800 560 C780 600 720 590 695 540 C670 480 680 340 720 300 Z" fill="#fff" stroke="{TEAL}" stroke-width="4"/>'
             f'<line x1="640" y1="260" x2="640" y2="470" stroke="{TEAL}" stroke-width="5"/>'
             f'<circle cx="530" cy="430" r="22" fill="#c2410c" opacity=".5"/>')
    return frame(title("Chest X-ray classifier") + sub("CNN: Normal or Tuberculosis-positive") + lungs +
                 box(120, 420, 200, 90, "X-ray") + arrow(330, 465, 440, 465) +
                 box(960, 420, 200, 90, "CNN", fill=TEAL, color="#fff") + arrow(830, 465, 950, 465))


def intrusion():
    return frame(title("Motion to alert") + sub("MOG2, optical flow, SVM (RBF)") +
                 flow(["Frames", "MOG2", "Optical flow", "5 features", "SVM"], y=260, accent=4) +
                 f'<rect x="300" y="450" width="680" height="190" rx="16" fill="#fff" stroke="{LINE}" stroke-width="2"/>'
                 f'<rect x="330" y="540" width="70" height="80" rx="8" fill="{TEAL}" opacity=".35"/>'
                 f'<rect x="560" y="500" width="90" height="120" rx="8" fill="none" stroke="#c2410c" stroke-width="4" stroke-dasharray="10 6"/>'
                 f'<path d="M700 580 l120 -30 m-18 -12 l18 12 l-14 16" fill="none" stroke="{TEAL_D}" stroke-width="4" stroke-linecap="round"/>')


def safecross():
    nodes = [(640, 330, "SafeCross"), (360, 520, "Text"), (640, 560, "Images"), (920, 520, "Voice")]
    lines = "".join(f'<line x1="640" y1="330" x2="{x}" y2="{y}" stroke="{TEAL}" stroke-width="3" stroke-dasharray="8 7"/>' for x, y, _ in nodes[1:])
    circles = "".join(
        f'<circle cx="{x}" cy="{y}" r="{78 if i == 0 else 58}" fill="{TEAL if i == 0 else "#fff"}" stroke="{TEAL}" stroke-width="3"/>'
        f'<text x="{x}" y="{y + 8}" text-anchor="middle" font-family="Arial" font-size="{28 if i == 0 else 25}" font-weight="700" fill="{"#fff" if i == 0 else INK}">{label}</text>'
        for i, (x, y, label) in enumerate(nodes))
    return frame(title("One shield across platforms") + sub("Text, image and voice signals in one dashboard") + lines + circles)


for name, builder in {
    "cve-severity-prediction": cve, "predictive-maintenance": maintenance, "healthcare-mlops-platform": mlops,
    "tuberculosis-detection": tb, "video-intrusion-detection": intrusion, "safecross-child-safety": safecross,
}.items():
    write(PROJ / f"{name}.svg", builder())

# ----------------------------------------------------------- brand assets
write(IMG / "favicon.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{TEAL}"/>
<text x="32" y="43" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="30" font-weight="700" fill="#fff">AB</text></svg>""")

write(IMG / "profile-placeholder.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 600" width="480" height="600" role="img" aria-hidden="true">
<rect width="480" height="600" fill="#e6efec"/><circle cx="240" cy="230" r="86" fill="{TEAL}" opacity=".85"/>
<path d="M70 600c0-110 77-190 170-190s170 80 170 190z" fill="{TEAL}" opacity=".85"/>
</svg>""")

write(IMG / "_og-source.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
<rect width="1200" height="630" fill="#0d1116"/><rect x="0" y="0" width="14" height="630" fill="{TEAL_L}"/>
<circle cx="1010" cy="170" r="260" fill="{TEAL}" opacity=".22"/><circle cx="1100" cy="520" r="170" fill="{TEAL_L}" opacity=".12"/>
<rect x="80" y="90" width="84" height="84" rx="20" fill="{TEAL_L}"/>
<text x="122" y="148" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="44" font-weight="700" fill="#07201d">AB</text>
<text x="80" y="300" font-family="Arial, Helvetica, sans-serif" font-size="74" font-weight="800" fill="#e8ecf1">Abdougafar</text>
<text x="80" y="385" font-family="Arial, Helvetica, sans-serif" font-size="74" font-weight="800" fill="{TEAL_L}">Badanaegougnon</text>
<text x="80" y="465" font-family="Arial, Helvetica, sans-serif" font-size="38" font-weight="600" fill="#e8ecf1">AI/ML Engineer | Python Developer</text>
<text x="80" y="525" font-family="Arial, Helvetica, sans-serif" font-size="28" fill="#9aa5b5">NLP · Computer vision · MLOps</text></svg>""")
print("SVGs written to", IMG)
