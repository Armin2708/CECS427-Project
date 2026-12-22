"""Build docs/slides/index.html. Network drawings come straight from the AuraScan CSV.
Run from the repository root: python3 docs/slides/build_slides.py"""
import csv

EDGES = [(r["source"], r["target"]) for r in csv.DictReader(open("data/aurascan_workflow.csv"))]
POS = {"LabelScanner": (90, 330), "IngredientParser": (290, 330), "RegRetriever": (500, 90), "LitRetriever": (500, 330),
       "InstRetriever": (500, 570), "EvidenceSynth": (720, 450), "ResearchCache": (930, 450), "GradeEngine": (1130, 330),
       "OrganMapper": (1130, 90), "Personalizer": (1340, 210), "ProductCard": (1500, 400), "ContentHub": (1640, 90)}
R = 30


def network(key, bad=(), guard=(), hot=(), zones=False, dim=False):
    # key keeps marker ids unique: a marker inside a hidden slide does not render
    s = ['<svg class="net" viewBox="0 0 1740 680" role="img" aria-label="AuraScan agent network">',
         '<defs>' + "".join(f'<marker id="{key}{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{m}" markerHeight="{m}" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
                            for i, c, m in [("a", "#9aa5b5", 7), ("h", "#d42b2b", 4)]) + '</defs>']
    if zones:
        for x, w, t in [(20, 790, "IN: 6 agents"), (840, 380, "CORE: 3 agents"), (1250, 470, "OUT: 3 agents")]:
            s.append(f'<rect x="{x}" y="10" width="{w}" height="660" rx="18" fill="#f1f4f8"/><text x="{x+22}" y="652" class="zone">{t}</text>')
    for u, v in EDGES:
        (x1, y1), (x2, y2) = POS[u], POS[v]
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** .5
        # bend every edge a little so two-way and collinear links stay distinct
        b = 0.16 if L > 260 else 0.08
        cx, cy = (x1 + x2) / 2 - dy * b, (y1 + y2) / 2 + dx * b
        def trim(px, py, r):
            ex, ey = cx - px, cy - py
            l = (ex * ex + ey * ey) ** .5
            return px + ex / l * r, py + ey / l * r
        (sx, sy), (tx, ty) = trim(x1, y1, R), trim(x2, y2, R + 4)
        h = (u, v) in hot
        s.append(f'<path d="M{sx:.0f} {sy:.0f}Q{cx:.0f} {cy:.0f} {tx:.0f} {ty:.0f}" fill="none" stroke="{"#d42b2b" if h else "#9aa5b5"}" '
                 f'stroke-width="{6 if h else 2}" opacity="{1 if h or not dim else .4}" marker-end="url(#{key}{"h" if h else "a"})"/>')
    for n, (x, y) in POS.items():
        f = "#d42b2b" if n in bad else "#1f5fd6" if n in guard else "#fff"
        s.append(f'<circle cx="{x}" cy="{y}" r="{R}" fill="{f}" stroke="#18202c" stroke-width="3"/>'
                 f'<text x="{x}" y="{y+62}" class="lab">{n}</text>')
    return "".join(s) + "</svg>"


def video(name, label):
    return f'<section class="film"><video src="video/{name}.mp4" muted playsinline preload="auto" aria-label="{label}"></video></section>'


def dots(k):
    return '<div class="dots">' + "".join(f'<i class="{"on" if i < k else ""}"></i>' for i in range(4)) + "</div>"


def bar(n, label, cls=""):
    return f'<tr class="{cls}"><th>{label}</th>' + "".join(
        f'<td><span class="track"><span style="width:{v/12:.1%}"></span></span><b>{v}/12</b></td>' for v in n) + "</tr>"


SIDE = {("RegRetriever", "OrganMapper"), ("RegRetriever", "ContentHub"), ("OrganMapper", "Personalizer"), ("OrganMapper", "ProductCard")}
SLIDES = [
    video("telephone", "The telephone game: a message changes as five children pass it on"),
    '<section class="dark"><h1>What if the players<br>were AI?</h1></section>',
    '<section><h2>One misread study can reach the user’s screen</h2><ol class="chain"><li class="bad"><b>LitRetriever</b>misreads a study</li><li><b>EvidenceSynth</b>writes it up</li><li><b>ResearchCache</b>saves it</li><li><b>GradeEngine</b>grades on it</li><li><b>ProductCard</b>shows it to the user</li></ol><p class="big">It’s the telephone game.</p></section>',
    '<section class="dark"><h1>One wrong claim.<br>One fact-checker.<br><em>Where does it go?</em></h1><p class="foot">AgentNet: hallucination cascades in multi-agent AI<br>Armin Rad, CECS 427 Dynamic Networks</p></section>',
    '<section><h2>Three questions</h2><ol class="ask"><li>How does one wrong claim spread?</li><li>Where should the one fact-checker go?</li><li>What if the mistake starts somewhere else?</li></ol></section>',
    '<section><h2>AuraScan is the case study. AgentNet is the app.</h2><div class="three"><div><h3>You give it</h3><p>A network CSV</p><p>The agent that starts the error</p><p>Threshold <i>q</i></p><p>Number of guards, and how to place them</p></div><div class="mid"><h3>AgentNet</h3><p>Builds the directed graph</p><p>Ranks the agents</p><p>Runs the cascade</p></div><div><h3>You get</h3><p>Who gets infected, step by step</p><p>Which agent was guarded</p><p>Charts and animations</p></div></div></section>',
    f'<section><h2>12 agents, 29 arrows: who reads whom</h2>{network("map", zones=True)}</section>',
    f'<section><h2>Agents believe what enough sources repeat</h2><p class="formula"><i>q</i> = <i>b</i> / (<i>a</i> + <i>b</i>)</p><div class="two"><div>{dots(1)}<h3><i>q</i> = 0.25: trusting</h3><p>1 of 4 sources is enough</p></div><div>{dots(2)}<h3><i>q</i> = 0.50: skeptical</h3><p>It takes 2 of 4 sources</p></div></div></section>',
    video("anim_agent_decision", "One agent deciding at q = 0.50"),
    '<section><h2>The whole simulation is one loop</h2><ol class="ask"><li>Look at every agent that is still right</li><li>Count how many of its sources are wrong</li><li><span>If that share reaches <i>q</i>, it turns wrong too</span></li><li>Repeat until nobody changes</li></ol></section>',
    video("demo_1_no_guard", "Terminal demo without a guard"),
    video("anim_aurascan_cascade", "Cascade without a guard"),
    f'<section><h2>The sensible guess: guard the biggest hub</h2>{network("hub", guard=["IngredientParser"], hot={e for e in EDGES if e[0]=="IngredientParser"}, dim=True).replace("#d42b2b","#1f5fd6")}</section>',
    video("demo_2_hub", "Terminal demo guarding the hub"),
    video("anim_hub_guard", "Cascade with the hub guarded"),
    video("demo_3_betweenness", "Terminal demo guarding by betweenness"),
    video("anim_before_after", "No guard compared with a guard on GradeEngine"),
    '<section class="dark"><h1>What if a different<br>source is wrong?</h1></section>',
    video("demo_4_bypass", "Terminal demo of the bypass"),
    video("anim_bypass", "Cascade from RegRetriever with GradeEngine guarded"),
    f'<section><h2>RegRetriever has a side door around the guard</h2>{network("side", bad=["RegRetriever"], guard=["GradeEngine"], hot=SIDE, dim=True)}</section>',
    '<section><h2>The best guard depends on where the error starts</h2><table><thead><tr><td></td><th>LitRetriever is wrong</th><th>RegRetriever is wrong</th></tr></thead><tbody>'
    + bar([8, 8], "No guard") + bar([8, 8], "Hub: IngredientParser") + bar([7, 7], "PageRank: ContentHub") + bar([3, 7], "Betweenness: GradeEngine", "win")
    + '</tbody></table><p class="note">Agents infected at <i>q</i> = 0.25. Lower is better.</p></section>',
    f'<section><h2>Two guards cut it to 4 of 12</h2>{network("two", bad=["RegRetriever", "EvidenceSynth", "ResearchCache", "ContentHub"], guard=["GradeEngine", "OrganMapper"], hot={("RegRetriever", "EvidenceSynth"), ("EvidenceSynth", "ResearchCache"), ("RegRetriever", "ContentHub")}, dim=True)}</section>',
    '<section><h2>Two wider tests</h2><div class="two pics"><figure><img src="../../results/s4_sweep.png" alt="Cascade size against threshold for three random network types"><figcaption>200-agent networks: spread collapses near <i>q</i> = 0.30</figcaption></figure><figure><img src="../../results/s6_herding.png" alt="Reviewer accuracy, independent against sequential"><figcaption>20 reviewers: independent votes beat copying</figcaption></figure></div></section>',
    '<section><h2>What I tested, and what is missing</h2><div class="three"><div><h3>Tested</h3><p>22 unit tests</p><p>Worked examples from lecture</p><p>AuraScan and random networks</p></div><div><h3>Limits</h3><p>An agent is fully right or fully wrong</p><p>No recovery once infected</p><p>The AuraScan network is simplified</p></div><div><h3>Next</h3><p>Trust some sources more</p><p>Let agents correct themselves</p><p>Set <i>q</i> from real logs</p></div></div></section>',
    '<section class="dark"><h1>Before you guard<br>the biggest hub,<br><em>check which way<br>the arrows point.</em></h1><p class="foot">Thanks for watching<br>github.com/Armin2708/CECS427-Project</p></section>',
]
CSS = """
*{box-sizing:border-box;margin:0}html,body{height:100%;background:#000;overflow:hidden}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;font-family:"Avenir Next",Avenir,"Segoe UI",sans-serif;color:#18202c}
section{position:absolute;inset:0;background:#fff;padding:90px 100px;display:none;flex-direction:column}section.show{display:flex}
h1{font-size:112px;line-height:1.12;font-weight:600;margin:auto 0}h2{font-size:64px;line-height:1.15;font-weight:600;margin-bottom:50px}
h3{font-size:42px;font-weight:600;margin-bottom:24px}p{font-size:36px;line-height:1.4}
.dark{background:#10151d;color:#fff}.dark em{font-style:normal;color:#ff7b72}.foot{color:#aab4c3;font-size:32px}
.film{padding:0;background:#fff}.film video{width:100%;height:100%;object-fit:contain}
.net{width:100%;flex:1;min-height:0}.lab{font-size:25px;font-weight:600;text-anchor:middle;fill:#18202c;paint-order:stroke;stroke:#fff;stroke-width:7px}.zone{font-size:27px;font-weight:600;fill:#5a6678}
.chain{list-style:none;padding:0;display:flex;gap:56px;margin-top:70px}.chain li{flex:1;border:3px solid #18202c;border-radius:16px;padding:34px 22px;font-size:29px;line-height:1.35;position:relative}
.chain b{display:block;font-size:31px;margin-bottom:10px}.chain .bad{background:#d42b2b;border-color:#d42b2b;color:#fff}.chain li+li:before{content:"→";position:absolute;left:-49px;top:50%;transform:translateY(-50%);font-size:42px;color:#d42b2b}
.big{font-size:52px;margin:auto 0}.big strong{color:#1f5fd6}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:70px;margin-top:60px}.three p{padding:20px 0;border-top:2px solid #d5dbe4}.three .mid h3{color:#1f5fd6}
.ask{padding:0;list-style:none;counter-reset:n;margin:auto 0;padding-bottom:60px}.ask li{counter-increment:n;font-size:54px;padding:34px 0;display:flex;gap:50px}.ask li:before{content:counter(n);color:#d42b2b;font-weight:600;width:44px}
.formula{font-size:92px;text-align:center;margin:30px 0 80px}.two{display:grid;grid-template-columns:1fr 1fr;gap:90px;text-align:center}
.dots{display:flex;gap:26px;justify-content:center;margin-bottom:44px}.dots i{width:92px;height:92px;border-radius:50%;border:4px solid #18202c}.dots .on{background:#d42b2b;border-color:#d42b2b}
table{width:100%;border-collapse:collapse;font-size:35px;margin-top:20px}th{text-align:left;font-weight:500;padding:32px 0}thead th{font-weight:600}td{padding:32px 30px 32px 0}tbody tr{border-top:2px solid #d5dbe4}
.track{display:inline-block;width:360px;height:34px;background:#eceff4;border-radius:6px;vertical-align:middle;margin-right:22px;overflow:hidden}.track span{display:block;height:100%;background:#d42b2b}td:nth-child(3) .track span{background:#9aa5b5}.win th{color:#1f5fd6;font-weight:600}.note{margin-top:auto;color:#5a6678;font-size:30px}
.pics{gap:60px}.pics img{width:100%}figcaption{font-size:34px;margin-top:20px}
"""
JS = """
const S=[...document.querySelectorAll('section')],stage=document.getElementById('stage');let i=Math.min(Math.max((parseInt(location.hash.slice(1))||1)-1,0),S.length-1);
function fit(){stage.style.transform=`translate(-50%,-50%) scale(${Math.min(innerWidth/1920,innerHeight/1080)})`}
function go(n){i=Math.min(Math.max(n,0),S.length-1);S.forEach((s,k)=>{s.classList.toggle('show',k===i);const v=s.querySelector('video');if(v){v.pause();if(k===i){v.currentTime=0;v.play().catch(()=>{})}}});history.replaceState(null,'','#'+(i+1))}
addEventListener('resize',fit);addEventListener('keydown',e=>{const v=S[i].querySelector('video');
if(['ArrowRight','PageDown','Enter'].includes(e.key))go(i+1);else if(['ArrowLeft','PageUp'].includes(e.key))go(i-1);
else if(e.key===' '){e.preventDefault();if(!v)go(i+1);else if(v.ended)go(i+1);else v.paused?v.play():v.pause()}
else if(e.key==='r'&&v){v.currentTime=0;v.play()}else if(e.key==='f')document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()});
fit();go(i);
"""
html = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>AgentNet: Where does the fact-checker go?</title><style>{CSS}</style></head><body><main id="stage">{"".join(SLIDES)}</main><script>{JS}</script></body></html>'
open("docs/slides/index.html", "w").write(html)
print(len(SLIDES), "slides")
