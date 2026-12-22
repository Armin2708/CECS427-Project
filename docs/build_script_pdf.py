"""Build docs/Presentation_Script.pdf from the Markdown script. Run from the repository root (needs reportlab)."""
import re
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.platypus import Paragraph, SimpleDocTemplate

body = PS("b", fontName="Helvetica", fontSize=13, leading=19, spaceAfter=9)
styles = {"# ": PS("t", fontName="Helvetica-Bold", fontSize=22, leading=28, spaceAfter=10),
          "## ": PS("h", fontName="Helvetica-Bold", fontSize=15, leading=20, spaceBefore=16, spaceAfter=8, keepWithNext=1)}
cue = PS("c", parent=body, fontSize=11, leading=15, textColor=HexColor("#1f5fd6"))
story = []
for block in open("docs/Presentation_Script.md").read().split("\n\n"):
    block = block.strip()
    if not block:
        continue
    mark = next((m for m in ("## ", "# ") if block.startswith(m)), "")
    txt = re.sub(r"`(.+?)`", r"\1", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", block[len(mark):].replace("&", "&amp;")))
    story.append(Paragraph(txt, styles.get(mark) or (cue if re.fullmatch(r"\*\*\[.*\]\*\*", block, re.S) else body)))
SimpleDocTemplate("docs/Presentation_Script.pdf", pagesize=letter, title="AgentNet presentation script", author="Armin Rad").build(story)
