"""Generate print-ready HTML from submission sources and a vector workflow."""

import json
import sys
from pathlib import Path
import markdown

sys.path.insert(0, ".")
from qualification import Evidence

Path(".tmp").mkdir(exist_ok=True)
schema = Evidence.model_json_schema()
Path("prompts/schema.json").write_text(json.dumps(schema, indent=2))
pack = """# Prompt pack

## Extraction contract

The system role contains the selected instruction below. The user role contains one untrusted message. Ollama receives the Pydantic JSON schema through its format parameter. No tools are available. Each value must be a string of at most 100 characters. Use an empty string for missing evidence.

"""
for name, title in [
    ("v1", "01 / Minimal quotation"),
    ("v2", "02 / Guided extraction"),
    ("repair", "03 / Retry suffix"),
]:
    pack += (
        "## "
        + title
        + "\n\n> "
        + Path("prompts/" + name + ".txt").read_text().strip()
        + "\n\n"
    )
pack += (
    """## Schema and validation

All seven keys are required. Extra properties are rejected. The complete machine contract is in prompts/schema.json.

"""
    + " · ".join("**" + k + "**" for k in schema["required"])
    + """

The compact baseline tests whether the schema alone conveys the field meanings. The guided variant defines each commercial cue and illustrates literal quotations. A retry resubmits the original message with the suffix above. Two retries bound latency and failed extraction creates a review.

Only quotes found in the message survive. Commercial signals must match an allowed expression. Rules fill supported gaps. Company and location remain descriptive. A quote can be present yet refer to a different person, so production use needs independent review of negation and attribution.
"""
)
Path("prompts/README.md").write_text(pack)
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1090" viewBox="0 0 1000 1090"><rect width="1000" height="1090" fill="white"/><defs><marker id="a" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#55848b"/></marker></defs>'
]


def arrow(path):
    svg.append(
        f'<path d="{path}" fill="none" stroke="#55848b" stroke-width="3" marker-end="url(#a)"/>'
    )


def box(x, y, w, label, sub, dark=False):
    bg, fg = ("#103442", "white") if dark else ("#e3f4f1", "#104a4c")
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="87" rx="13" fill="{bg}"/>')
    for offset, size, weight, txt in [(35, 22, 700, label), (65, 18, 400, sub)]:
        svg.append(
            f'<text x="{x + w / 2}" y="{y + offset}" fill="{fg}" font-family="Arial" font-size="{size}" font-weight="{weight}" text-anchor="middle">{txt}</text>'
        )


box(100, 10, 360, "Instagram", "DM, comment or lead form")
box(540, 10, 360, "Website", "Contact form")
arrow("M280 97V120H500V144")
arrow("M720 97V120H500V144")
for i, (a, b) in enumerate(
    [
        ("Webhook intake", "Validate • normalise • event ledger"),
        ("Identity and consent", "Match email, phone or handle"),
        ("Qualification", "Ollama → schema → quotes or offline rules"),
        ("SQLite or PostgreSQL", "Evidence • score • confidence • history"),
        ("Routing policy", "Check status and outreach limits"),
    ]
):
    y = 145 + i * 128
    box(270, y, 460, a, b, True)
    arrow(f"M500 {y + 87}v40")
box(13, 273, 221, "Safety hold", "Skip extraction")
arrow("M270 316H235")
arrow("M123 360V573H269")
box(765, 401, 222, "Bounded retries", "Repair or review")
arrow("M730 444H764")
box(765, 529, 222, "Recovery queue", "Manual replay")
arrow("M876 488V528")
arrow("M730 572H764")
arrow("M987 572H997V188H731")
for i, (a, b) in enumerate(
    [
        ("Hot", "Offer → select → book"),
        ("Warm", "Clarify • 24h reminder"),
        ("Cold", "Park outside scope"),
        ("Review / stop", "Assign or suppress"),
    ]
):
    x = 10 + 248 * i
    box(x, 800, 235, a, b)
    arrow(f"M500 784H{x + 117}V799")
arrow("M127 887V910H4V188H269")
arrow("M375 887V910H4V188H269")
box(
    100,
    953,
    800,
    "Local traces • OTLP export • reviewer feedback",
    "Policy • latency • tokens • corrections → future evaluation",
)
arrow("M871 887V952")
svg.append("</svg>")
vec = "".join(svg)
Path("docs/WORKFLOW.svg").write_text(vec)
names = [
    "SUBMISSION_INDEX",
    "WORKFLOW_DIAGRAM",
    "PROMPT_PACK",
    "SCORING_RUBRIC",
    "EVALUATION_REPORT",
    "MINI_PRD",
    "DEMO_VIDEO",
    "REFLECTION",
    "QA_REPORT",
]
for i, name in enumerate(names):
    path = Path("docs/" + name + ".md")
    if i == 1:
        content = "<h1>Lead automation workflow</h1>" + vec
    elif i == 2:
        content = markdown.markdown(pack, extensions=["tables"])
    elif path.exists():
        content = markdown.markdown(
            path.read_text(), extensions=["tables", "fenced_code"]
        )
    else:
        continue
    key = f"{i:02}_{name}"
    head = f'<div class="head"><b>LeadPilot AI</b><span>PREWISE　 /　 AI WORKFLOWS　 /　 {i:02}</span></div>'
    pages = [
        head
        + part
        + "<footer>Harjapan Singh Bhatia　 /　 Agentic AI Lead Automation　 /　 Prewise</footer>"
        for part in content.split("<p>PAGEBREAK</p>")
    ]
    css = """@page{size:A4;margin:15mm 17mm}body{font:15px/1.48 'Segoe UI',Arial;color:#253e4a;margin:0}.head,footer{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #107a71;font-size:12px;letter-spacing:1px;padding:0 0 12px;color:#126b64}.head b{font-size:20px;letter-spacing:-.5px}footer{margin-top:23px;border-top:1px solid #bdd7d2;border-bottom:none;padding:11px 0;font-size:11px;letter-spacing:.4px}h1{font-size:33px;letter-spacing:-1px;line-height:1.1;color:#112e40;margin:23px 0 16px}h2{font-size:18px;color:#146a61;margin:17px 0 6px}p,ol,ul{margin:8px 0}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:7px 8px;border-bottom:1px solid #dbe5e7;text-align:left}th{background:#123444;color:white}tr:nth-child(even){background:#eff7f6}blockquote,pre{margin:9px 0;padding:10px 14px;border-left:4px solid #148077;background:#eff7f6;font-size:14px;white-space:pre-wrap}blockquote p{margin:0}a{color:#006b62}svg{width:100%;height:auto}section+section{break-before:page}*{overflow-wrap:anywhere}"""
    if i in (2, 5):
        css += "body{font-size:13.5px;line-height:1.37}blockquote{font-size:13px;padding:7px;white-space:normal}h2{margin:12px 0 4px}footer{margin-top:10px}"
    if i in (4, 5, 8):
        css += (
            "body{font-size:14px}td,th{font-size:13px;padding:6px}h2{margin:13px 0 4px}"
        )
    if i in (0, 4, 8):
        css += "body{font-size:13.5px;line-height:1.36}td,th{font-size:13px;padding:5px}h2{margin:11px 0 4px}h1{margin:16px 0 10px}footer{margin-top:12px}"
    Path(".tmp/" + key + ".html").write_text(
        '<meta charset="utf-8"><style>'
        + css
        + "</style>"
        + "".join("<section>" + p + "</section>" for p in pages)
    )
