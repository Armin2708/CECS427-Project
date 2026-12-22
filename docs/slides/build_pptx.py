"""Build docs/Presentation_Slides.pptx with the demo videos embedded and set to play automatically.
Run from the repository root: python3 docs/slides/build_pptx.py  (needs python-pptx, ffmpeg)"""
import os, re, subprocess, tempfile
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches as I, Pt

INK, WHITE, RED, BLUE, GREY = T.TEXT_1, T.BACKGROUND_1, T.ACCENT_1, T.ACCENT_2, T.TEXT_2
prs = Presentation()
prs.slide_width, prs.slide_height = I(13.333), I(7.5)

# Theme colors and fonts
master_part = prs.slide_master.part
theme = next(r.target_part for r in master_part.rels.values() if r.reltype.endswith("/theme"))
root = etree.fromstring(theme.blob)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
for tag, hexv in dict(dk1="18202C", lt1="FFFFFF", dk2="5A6678", lt2="F1F4F8", accent1="D42B2B", accent2="1F5FD6",
                      accent3="9AA5B5", accent4="10151D", accent5="FF7B72", accent6="D5DBE4").items():
    el = root.find(f".//{A}clrScheme/{A}{tag}")
    for c in list(el):
        el.remove(c)
    etree.SubElement(el, f"{A}srgbClr", val=hexv)
for f in ("majorFont", "minorFont"):
    root.find(f".//{A}{f}/{A}latin").set("typeface", "Arial")
theme._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

LAY_TITLE, LAY_BLANK = prs.slide_layouts[5], prs.slide_layouts[6]
for owner in (prs.slide_master, *prs.slide_layouts):
    for ph in list(owner.placeholders):
        if ph.placeholder_format.type in (13, 15, 16):  # unused number, footer and date boxes
            ph._element.getparent().remove(ph._element)
t = next(p for p in LAY_TITLE.placeholders if p.placeholder_format.type == 1)
t.left, t.top, t.width, t.height = I(.7), I(.5), I(11.93), I(.95)
t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
bp = t.text_frame._txBody.find(qn("a:bodyPr"))
for k in ("lIns", "rIns"):
    bp.set(k, "0")
ls = t.text_frame._txBody.find(qn("a:lstStyle"))
for c in list(ls):
    ls.remove(c)
ls.append(etree.fromstring('<a:lvl1pPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" algn="l"><a:defRPr sz="3600" b="1"/></a:lvl1pPr>'))


def text(s, x, y, w, h, paras, size=24, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, gap=0):
    """paras: list of paragraphs; each a string or a list of (text, color, bold) runs."""
    tf = s.shapes.add_textbox(I(x), I(y), I(w), I(h)).text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(gap)
        for r in ([(runs, color, bold)] if isinstance(runs, str) else runs):
            q = p.add_run()
            q.text, q.font.size, q.font.bold = r[0], Pt(size), r[2]
            q.font.color.theme_color = r[1]
    return tf


def slide(title=None, notes="", dark=False):
    s = prs.slides.add_slide(LAY_TITLE if title else LAY_BLANK)
    if title:
        s.shapes.title.text = title
    if dark:
        s.background.fill.solid()
        s.background.fill.fore_color.theme_color = T.ACCENT_4
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def statement(lines, notes, foot=None):
    """Dark slide with one big sentence in the title placeholder."""
    s = slide(" ", notes, dark=True)
    ti = s.shapes.title
    ti.left, ti.top, ti.width, ti.height = I(.7), I(1.4), I(11.9), I(3.9)
    tf = ti.text_frame
    for i, (line, c) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        r = p.add_run()
        r.text, r.font.size = line, Pt(54)
        r.font.color.theme_color = c
    if foot:
        text(s, .7, 6.1, 11.9, .9, foot, size=18, color=T.ACCENT_3)


def picture(title, path, alt, notes):
    s = slide(title, notes)
    pic = s.shapes.add_picture(path, I(.5), I(1.75), width=I(12.33))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return s


TIMING = """<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{ms}" fill="hold"/><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
<p:video><p:cMediaNode vol="80000"><p:cTn id="7" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>"""


def video(name, alt, notes, dark=False):
    s = slide(notes=notes, dark=dark)
    f = f"docs/slides/video/{name}.mp4"
    w, h, dur = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,duration",
                                "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().split(",")
    vw = 13.333
    vh = vw * int(h) / int(w)
    with tempfile.TemporaryDirectory() as d:
        poster = os.path.join(d, "p.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-frames:v", "1", poster], check=True)
        m = s.shapes.add_movie(f, 0, I((7.5 - vh) / 2), I(vw), I(vh), poster_frame_image=poster, mime_type="video/mp4")
    m._element.nvPicPr.cNvPr.set("descr", alt)
    old = s._element.find(qn("p:timing"))
    if old is not None:
        s._element.remove(old)
    s._element.append(etree.fromstring(TIMING.format(ms=int(float(dur) * 1000), sid=m.shape_id)))


def columns(title, cols, notes):
    s = slide(title, notes)
    for i, (head, items, c) in enumerate(cols):
        x = .7 + i * 4.15
        text(s, x, 2.0, 3.65, .5, [head], size=26, color=c, bold=True)
        for j, it in enumerate(items):
            y = 2.75 + j * 1.0
            ln = s.shapes.add_connector(1, I(x), I(y), I(x + 3.65), I(y))
            ln._element.remove(ln._element.find(qn("p:style")))  # drops the default shadow
            ln.line.color.theme_color, ln.line.width = T.ACCENT_6, Pt(1.25)
            text(s, x, y, 3.65, 1.0, [it], size=20, anchor=MSO_ANCHOR.MIDDLE)


def steps(title, items):
    s = slide(title)
    for i, it in enumerate(items):
        y = 2.1 + i * 1.15
        text(s, .7, y, .7, .8, [str(i + 1)], size=32, color=RED, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 1.5, y, 11.1, .8, [it], size=32, anchor=MSO_ANCHOR.MIDDLE)


# 1-10: story, question, app, network, rule
video("telephone", "The telephone game: a message changes as five children pass it on", "")
statement([("What if the players", WHITE), ("were AI?", WHITE)], "")
s = slide("One misread study can reach the user’s screen", "0:30. Follow one false claim. Suppose there is budget for one check.")
for i, (n, d) in enumerate([("LitRetriever", "misreads a study"), ("EvidenceSynth", "writes it up"), ("ResearchCache", "saves it"),
                            ("GradeEngine", "grades on it"), ("ProductCard", "shows the user")]):
    x = .7 + i * 2.46
    b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, I(x), I(2.2), I(2.08), I(1.35))
    b.adjustments[0], b.shadow.inherit = .1, False
    b.fill.solid()
    b.fill.fore_color.theme_color = RED if i == 0 else WHITE
    b.line.color.theme_color, b.line.width = RED if i == 0 else INK, Pt(1.75)
    tf = b.text_frame
    tf.margin_left = tf.margin_right = I(.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for j, (t_, sz) in enumerate([(n, 18), (d, 16)]):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text, r.font.size, r.font.bold = t_, Pt(sz), j == 0
        r.font.color.theme_color = WHITE if i == 0 else INK
    if i:
        a = s.shapes.add_connector(1, I(x - .36), I(2.875), I(x - .04), I(2.875))
        a._element.remove(a._element.find(qn("p:style")))
        a.line.color.theme_color, a.line.width = RED, Pt(2.5)
        a.line._get_or_add_ln().append(etree.fromstring('<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle"/>'))
text(s, .7, 4.6, 11.9, .8, ["It’s the telephone game."], size=32)
statement([("One wrong claim.", WHITE), ("One fact-checker.", WHITE), ("Where does it go?", T.ACCENT_5)], "",
          ["AgentNet: hallucination cascades in multi-agent AI", "Armin Rad, CECS 427 Dynamic Networks"])
steps("Three questions", ["How does one wrong claim spread?", "Where should the one fact-checker go?", "What if the mistake starts somewhere else?"])
columns("AuraScan is the case study. AgentNet is the app.", [
    ("You give it", ["A network CSV", "The agent that starts the error", "Threshold q", "How many guards, and how to place them"], INK),
    ("AgentNet", ["Builds the directed graph", "Ranks the agents", "Runs the cascade"], BLUE),
    ("You get", ["Who gets infected, step by step", "Which agent was guarded", "Charts and animations"], INK)],
    "1:30. Separate the case study from the software. Inputs, algorithm, outputs.")
picture("12 agents, 29 arrows: who reads whom", "docs/slides/img/map.png", "AuraScan network: 6 IN agents, 3 core agents, 3 OUT agents",
        "2:15. Nodes are agents. An arrow from u to v means v reads u. Then name it: a directed graph with a bow-tie shape.")
s = slide("Agents believe what enough sources repeat", "3:30. Give the intuition first, then name it: coordination game and linear threshold.")
text(s, .7, 1.9, 11.93, 1, ["q = b / (a + b)"], size=48, align=PP_ALIGN.CENTER)
for x, k, h, d in [(1.2, 1, "q = 0.25: trusting", "1 of 4 sources is enough"), (7.13, 2, "q = 0.50: skeptical", "It takes 2 of 4 sources")]:
    for j in range(4):
        o = s.shapes.add_shape(MSO_SHAPE.OVAL, I(x + .85 + j * .87), I(3.6), I(.68), I(.68))
        o.shadow.inherit = False
        o.fill.solid()
        o.fill.fore_color.theme_color = RED if j < k else WHITE
        o.line.color.theme_color, o.line.width = RED if j < k else INK, Pt(2.25)
    text(s, x, 4.65, 5, .5, [h], size=26, bold=True, align=PP_ALIGN.CENTER)
    text(s, x, 5.3, 5, .5, [d], size=22, align=PP_ALIGN.CENTER)

# 9-21: the rule in action, then the demo
video("anim_agent_decision", "One agent deciding at q = 0.50", "4:30. Narrate each source turning red.")
steps("The whole simulation is one loop", ["Look at every agent that is still right", "Count how many of its sources are wrong", "If that share reaches q, it turns wrong too", "Repeat until nobody changes"])
video("demo_1_no_guard", "Terminal run with no guard: 8 of 12 infected", "5:30. App demo, run 1: no guard.", dark=True)
video("anim_aurascan_cascade", "Cascade with no guard: 8 of 12 infected", "6:00. Count the five steps.")
picture("The sensible guess: guard the biggest hub", "docs/slides/img/map_hub.png", "IngredientParser and its six outgoing arrows",
        "6:40. Ask the viewer to pause and guess.")
video("demo_2_hub", "Terminal run guarding the hub: 8 of 12 infected", "7:15. App demo, run 2: guard the hub.", dark=True)
video("anim_hub_guard", "No guard compared with guarding the hub: both 8 of 12", "7:45. Nothing changes: the guard sits upstream of the error.")
video("demo_3_betweenness", "Terminal run guarding GradeEngine: 3 of 12 infected", "8:20. App demo, run 3: betweenness picks GradeEngine.", dark=True)
video("anim_before_after", "No guard compared with guarding GradeEngine: 8 of 12 and 3 of 12", "8:50. The three OUT agents stay clean.")
statement([("What if a different", WHITE), ("source is wrong?", WHITE)], "9:30. Second twist. Ask the viewer to predict again.")
video("demo_4_bypass", "Terminal run with RegRetriever wrong: 7 of 12 infected", "9:45. App demo, run 4: same guard, different source.", dark=True)
video("anim_bypass", "Cascade from RegRetriever with GradeEngine guarded: 7 of 12", "10:15. The claim goes around the guard.")
picture("RegRetriever has a side door around the guard", "docs/slides/img/map_side.png", "Arrows from RegRetriever to OrganMapper and ContentHub avoid GradeEngine",
        "10:40. Trace the red arrows.")

# 22-26: results, wider tests, limits, close
s = slide("The best guard depends on where the error starts", "11:20. Compare the two groups of bars.")
cd = CategoryChartData()
cd.categories = ["No guard", "Hub: IngredientParser", "PageRank: ContentHub", "Betweenness: GradeEngine"]
cd.add_series("LitRetriever is wrong", (8, 8, 7, 3))
cd.add_series("RegRetriever is wrong", (8, 8, 7, 7))
ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(.7), I(1.7), I(11.93), I(5.3), cd).chart
ch.font.size, ch.has_title = Pt(16), True
ch.chart_title.text_frame.text = "Agents infected, out of 12 (q = 0.25)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(18)
ch.has_legend, ch.legend.position, ch.legend.include_in_layout = True, XL_LEGEND_POSITION.BOTTOM, False
ch.value_axis.visible, ch.value_axis.has_major_gridlines = False, False
ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 12
pl = ch.plots[0]
pl.gap_width, pl.overlap, pl.has_data_labels = 70, -5, True
pl.data_labels.position, pl.data_labels.show_value = XL_LABEL_POSITION.OUTSIDE_END, True
pl.data_labels.font.size, pl.data_labels.font.bold = Pt(20), True
for se, c in zip(pl.series, (RED, T.ACCENT_3)):
    se.format.fill.solid()
    se.format.fill.fore_color.theme_color = c
picture("Two guards cut it to 4 of 12", "docs/slides/img/map_two.png", "GradeEngine and OrganMapper guarded; four agents infected, including ContentHub",
        "12:00. No single guard gets below 7 of 12 here. With two, ContentHub is still infected.")
s = slide("Two wider tests", "12:30. About 90 seconds for both.")
for x, f, alt, cap in [(.7, "s4_sweep", "Cascade size against threshold", "200 agents: spread collapses near q = 0.30"),
                       (6.92, "s6_herding", "Reviewer accuracy, independent against sequential", "20 reviewers: independent votes beat copying")]:
    pic = s.shapes.add_picture(f"results/{f}.png", I(x), I(1.75), width=I(5.71))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    text(s, x, 5.85, 5.71, .8, [cap], size=20)
columns("What I tested, and what is missing", [
    ("Tested", ["22 unit tests", "Worked examples from lecture", "AuraScan and random networks"], INK),
    ("Limits", ["Agents are fully right or fully wrong", "No recovery once infected", "The AuraScan network is simplified"], INK),
    ("Next", ["Trust some sources more", "Let agents correct themselves", "Set q from real logs"], INK)], "14:00. Be direct about the limits.")
statement([("Before you guard", WHITE), ("the biggest hub,", WHITE), ("check which way", T.ACCENT_5), ("the arrows point.", T.ACCENT_5)], "15:15. Close.",
          ["Thanks for watching", "github.com/Armin2708/CECS427-Project"])

# Speaker notes: the spoken script, one section per slide
script = re.findall(r"^## Slide \d+ \((.*?)\)[^\n]*\n(.*?)(?=^## |\Z)", open("docs/Presentation_Script.md").read(), re.S | re.M)
assert len(script) == len(prs.slides), (len(script), len(prs.slides))
for sl, (when, body) in zip(prs.slides, script):
    sl.notes_slide.notes_text_frame.text = f"[{when}]\n" + body.strip().replace("**", "").replace("\n\n", "\n")
prs.core_properties.title, prs.core_properties.author = "AgentNet: Where does the fact-checker go?", "Armin Rad"
prs.save("docs/Presentation_Slides.pptx")
print(len(prs.slides), "slides")
