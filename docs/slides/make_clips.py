"""Make the slide videos in docs/slides/video/.
  telephone      the telephone-game opening
  demo_*         runs each AgentNet command and types out its real output
  anim_*         AgentNet's own animations from results/, slowed down for narration
Run from the repository root: python3 docs/slides/make_clips.py  (needs ffmpeg; uses macOS fonts)"""
import os, shlex, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

OUT = "docs/slides/video"
SECONDS_PER_STEP = 4.0      # animation speed
SECONDS_PER_LINE = 1.4      # terminal speed
ANIMS = ["anim_agent_decision", "anim_aurascan_cascade", "anim_hub_guard", "anim_before_after", "anim_bypass"]
SOURCE_FPS = 0.85           # speed the animations in results/ were made at
BASE = "--data data/aurascan_workflow.csv --q 0.25"
DEMOS = {
    "demo_1_no_guard": f"simulate {BASE} --seeds LitRetriever",
    "demo_2_hub": f"simulate {BASE} --seeds LitRetriever --verifiers 1 --strategy hub",
    "demo_3_betweenness": f"simulate {BASE} --seeds LitRetriever --verifiers 1 --strategy betweenness",
    "demo_4_bypass": f"simulate {BASE} --seeds RegRetriever --verifiers 1 --strategy betweenness",
}
W, H, X, Y, LH = 1920, 1080, 90, 80, 56
MONO = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 34)
ARIAL = "/System/Library/Fonts/Supplemental/Arial{}.ttf"
COLS = int((W - 2 * X) / MONO.getlength("M"))
INK, DIM, RED, BLUE, BG = "#e8ecf2", "#8b96a8", "#ff7b72", "#79b8ff", "#10151d"
ENC = ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def encode(shots, name):
    """shots: list of (image, seconds)."""
    with tempfile.TemporaryDirectory() as tmp:
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w") as f:
            for i, (im, secs) in enumerate(shots + [(shots[-1][0], 0.04)]):
                p = os.path.join(tmp, f"{i:04d}.png")
                im.save(p, compress_level=1)
                f.write(f"file '{p}'\nduration {secs}\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=30", *ENC, f"{OUT}/{name}.mp4"], check=True)
    return name


def wrap(text, width, sep=" ", indent=""):
    lines, cur = [], ""
    for word in text.split(sep):
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = indent + word
        else:
            cur = f"{cur} {word}" if cur else word
    return lines + [cur]


def demo(name, args):
    out = subprocess.run([sys.executable, "-B", "-m", "agentnet", *shlex.split(args)],
                         capture_output=True, text=True, check=True).stdout.rstrip().splitlines()
    cmd = wrap("$ python3 -m agentnet " + args, COLS - 2, indent="    ")

    def shot(lines):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        for i, (t, c) in enumerate(lines):
            d.text((X, Y + i * LH), t, font=MONO, fill=c)
        return im

    def color(line):
        return RED if line.startswith("Adopted") else BLUE if line.startswith("Verifiers") else INK if line.lstrip().startswith("step") else DIM

    shots = []
    for n in range(2, sum(map(len, cmd)) + 1, 2):
        left, part = n, []
        for l in cmd:
            part.append((l[:left], INK))
            left -= len(l)
            if left <= 0:
                break
        shots.append((shot(part), 0.08))
    done = [(l, INK) for l in cmd]
    shots.append((shot(done), 2))
    done.append(("", INK))
    for line in out:
        done += [(l, color(line)) for l in wrap(line, COLS - 2)]
        shots.append((shot(done), SECONDS_PER_LINE))
    shots.append((shot(done), 4))
    return encode(shots, name)


def telephone():
    said = ["Meet me at the park after lunch", "Meet me at the park after lunch", "Meet me at the shark after lunch",
            "Meet the shark after lunch", "The shark ate my lunch!"]
    big, mid = ImageFont.truetype(ARIAL.format(" Bold"), 72), ImageFont.truetype(ARIAL.format(" Bold"), 38)
    red, dark = "#d42b2b", "#18202c"
    xs = [220 + i * 370 for i in range(5)]

    def shot(n):
        im = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(im)
        d.text((100, 80), "The telephone game", font=big, fill=dark)
        for i, x in enumerate(xs):
            c = red if i < n and i >= 2 else dark
            d.pieslice((x - 105, 800, x + 105, 1060), 180, 360, fill="white", outline=c, width=7)     # shoulders
            d.ellipse((x - 72, 650, x + 72, 794), fill="white", outline=c, width=7)                   # head
            for e in (-26, 26):
                d.ellipse((x + e - 7, 704, x + e + 7, 718), fill=c)
            if i == n - 1:
                d.ellipse((x - 14, 738, x + 14, 766), fill=c)                                         # talking
            else:
                d.arc((x - 28, 716, x + 28, 762), 25, 155, fill=c, width=6)
            if i < n:
                d.rounded_rectangle((x - 165, 330, x + 165, 575), 26, fill="#fdecec" if i >= 2 else "#f1f4f8", outline=c, width=5)
                d.polygon([(x - 20, 573), (x + 20, 573), (x, 616)], fill=c)
                lines = wrap(said[i], 13)
                for j, l in enumerate(lines):
                    d.text((x, 452 + (j - (len(lines) - 1) / 2) * 50), l, font=mid, fill=c, anchor="mm")
        return im

    return encode([(shot(0), 9)] + [(shot(n), s) for n, s in [(1, 6), (2, 5), (3, 6), (4, 7), (5, 10)]], "telephone")


def slow(name):
    k = SECONDS_PER_STEP * SOURCE_FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"results/{name}.mp4", "-vf",
                    f"setpts={k}*PTS,fps=30,tpad=stop_mode=clone:stop_duration={SECONDS_PER_STEP}", *ENC, f"{OUT}/{name}.mp4"], check=True)
    return name


def main():
    os.makedirs(OUT, exist_ok=True)
    ex = ThreadPoolExecutor(4)
    jobs = [ex.submit(telephone)] + [ex.submit(demo, *d) for d in DEMOS.items()] + [ex.submit(slow, a) for a in ANIMS]
    for j in jobs:
        n = j.result()
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{OUT}/{n}.mp4"], capture_output=True, text=True).stdout.strip()
        print(f"{n}: {float(dur):.0f}s")


if __name__ == "__main__":
    main()
