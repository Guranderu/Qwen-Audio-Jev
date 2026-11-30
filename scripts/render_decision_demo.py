#!/usr/bin/env python3
"""Render the four-task README walkthrough. Optional dependency: Pillow >= 10.

python scripts/render_decision_demo.py [--font-dir /path/to/fonts]

Render task setup and example decision outputs from the bundled demo data.
"""

import argparse
import math
from pathlib import Path
import json

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets"
WIDTH, HEIGHT, SCALE = 1280, 850, 2
BG, PANEL, LINE = "#211a31", "#2c213e", "#665079"
WHITE, MUTED, LILAC = "#fcfaff", "#c5b4d8", "#d3b5ff"
TABS = ("Choice", "Noul", "Score", "Streaming decisions")
TAB_RECTS = ((36, 112, 258, 158), (274, 112, 496, 158),
             (512, 112, 734, 158), (750, 112, 1244, 158))


class Canvas:
    def __init__(self, font_paths):
        self.image = Image.new("RGB", (WIDTH*SCALE, HEIGHT*SCALE), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.font_paths = font_paths
        self.font_cache = {}

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self.font_cache:
            self.font_cache[key] = ImageFont.truetype(self.font_paths[bold], size*SCALE)
        return self.font_cache[key]

    def box(self, rect, fill=PANEL, outline=LINE, radius=12, width=1):
        self.draw.rounded_rectangle(tuple(round(v*SCALE) for v in rect), radius*SCALE,
                                    fill, outline, width*SCALE)

    def line(self, points, color=LINE, width=1):
        self.draw.line([(round(x*SCALE), round(y*SCALE)) for x, y in points],
                       fill=color, width=round(width*SCALE), joint="curve")

    def circle(self, x, y, r, fill=None, outline=None):
        self.draw.ellipse(tuple(round(v*SCALE) for v in (x-r, y-r, x+r, y+r)),
                          fill=fill, outline=outline, width=SCALE)

    def text(self, x, y, value, size=20, color=WHITE, bold=False):
        self.draw.text((round(x*SCALE), round(y*SCALE)), str(value),
                       font=self.font(size, bold), fill=color, anchor="lt")

    def wrapped(self, x, y, value, width, size=20, spacing=27, cursor=False):
        row = ""
        for word in value.split():
            trial = (row + " " + word).strip()
            if self.draw.textlength(trial, font=self.font(size)) > width*SCALE:
                self.text(x, y, row, size)
                y += spacing
                row = word
            else:
                row = trial
        self.text(x, y, row, size)
        if cursor:
            end = x + self.draw.textlength(row, font=self.font(size))/SCALE
            self.line([(end+3, y), (end+3, y+size)], LILAC, 2)

    def finish(self):
        return self.image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


def clamp(x):
    return min(1, max(0, x))


def render(scene, index, t, fonts):
    c = Canvas(fonts)
    phase = 0 if t < .8 else 1 if t < 2.8 else 2 if t < 4.8 else 3 if t < 5.6 else 4
    ready = t >= 6.4
    stream = scene["task"] == "streaming"
    frame_index = min(len(scene.get("frames", [None]))-1, max(0, round((t-6.4)/.16)))
    c.text(36, 27, "Qwen-Audio-Jev", 31, bold=True)
    c.text(36, 75, "Choose a task. Write a prompt. Define the answers. Add audio. Decide.", 20, MUTED)
    c.text(1027, 35, f"{index+1:02d} / 04", 22, LILAC, True)
    c.text(1120, 37, "JEV-TINY" if stream else "JEV", 18, MUTED, True)

    active_tab = (index-1) % 4 if t < .32 else index
    for i, (label, rect) in enumerate(zip(TABS, TAB_RECTS)):
        active = i == active_tab
        c.box(rect, "#dcc4ff" if active else PANEL, LILAC if active else LINE, radius=9)
        c.text(rect[0]+19, 127, label, 20, "#39244f" if active else MUTED, active)
    if phase == 0:
        x = TAB_RECTS[index][0] + 155
        y = 144
        if .24 <= t <= .56:
            c.circle(x, y, 11, outline=LILAC)
        c.draw.polygon([(x*SCALE, y*SCALE), ((x+4)*SCALE, (y+23)*SCALE),
                        ((x+10)*SCALE, (y+15)*SCALE), ((x+20)*SCALE, (y+14)*SCALE)], fill=WHITE)

    for i, rect in enumerate(((36, 186, 562, 316), (36, 328, 562, 535), (36, 547, 562, 653))):
        c.box(rect, outline=LILAC if phase == i+1 else LINE, width=2 if phase == i+1 else 1)
    c.text(57, 202, "PROMPT", 14, LILAC, True)
    question = scene["question"]
    typed = question[:round(len(question)*clamp((t-.8)/1.85))]
    if t < .8:
        c.text(57, 241, "Write a natural-language question...", 19, MUTED)
    else:
        c.wrapped(57, 235, typed, 482, 20, 27, phase == 1)

    criterion_title = "ANSWER OPTIONS" if index == 0 else "ORDERED LEVELS" if index == 2 else "PROPOSITION CRITERIA"
    c.text(57, 344, criterion_title, 14, LILAC, True)
    criteria = scene["criteria"]
    rows = list(criteria.items()) if isinstance(criteria, dict) else [(str(i+1), v) for i, v in enumerate(criteria)]
    row_height = 29 if index == 2 else 35
    for i, (key, value) in enumerate(rows):
        label = key[1] if index == 0 else key
        content = key[4:] if index == 0 else value
        progress = clamp((t-2.8)/1.8*len(rows)-i)
        shown = content[:round(len(content)*progress)]
        y = 377 + i*row_height
        badge_width = 30 if index in (0, 2) else 58
        c.box((57, y-2, 57+badge_width, y+23), "#433056", "#78618d", radius=5)
        c.text(64, y+2, label, 16, LILAC, True)
        if t >= 2.8:
            c.text(68+badge_width, y+2, shown, 17)
            if phase == 2 and 0 < progress < 1:
                end = 68+badge_width+c.draw.textlength(shown, font=c.font(17))/SCALE
                c.line([(end+2, y), (end+2, y+20)], LILAC, 2)
    if index == 2 and t >= 4.5:
        c.text(57, 516, "score_values: [1, 2, 3, 4, 5]", 13, MUTED)
    if stream and t >= 4.5:
        c.text(57, 493, "task: noul   |   streaming: true", 17, MUTED)
        c.text(57, 518, "Decision interval: 160 ms", 13, MUTED)

    c.text(57, 562, "INCOMING AUDIO" if stream else "AUDIO INPUT", 14, LILAC, True)
    if t < 4.8:
        c.text(57, 601, "Attach audio clips..." if index == 1 else "Attach audio...", 19, MUTED)
    else:
        for track, audio in enumerate(scene["audio"]):
            two = len(scene["audio"]) == 2
            y = 602 + track*31 if two else 614
            c.text(57, y-10, "reference" if two and track == 0 else "comparison" if two else "audio_0", 13, MUTED)
            bins = audio["waveform"]
            count = min(84, len(bins))
            for i in range(count):
                amplitude = bins[round(i*(len(bins)-1)/max(1, count-1))]
                x = 164 + 373*i/max(1, count-1)
                h = max(2, amplitude*(17 if two else 36))
                lit = not stream or (ready and i/max(1, count-1) <= frame_index/40)
                c.line([(x, y-h/2), (x, y+h/2)], LILAC if lit else "#6c557f", 2)
            if stream and ready:
                x = 164 + 373*frame_index/40
                c.line([(x, y-22), (x, y+22)], WHITE, 2)

    # Shared model node, with a visible input and output path.
    for y in (250, 430, 602):
        c.line([(562, y), (588, y), (588, 414), (608, 414)], "#8a6ba4", 2)
    c.line([(726, 414), (780, 414)], LILAC, 2)
    c.draw.polygon([(772*SCALE, 408*SCALE), (780*SCALE, 414*SCALE), (772*SCALE, 420*SCALE)], fill=LILAC)
    c.circle(667, 414, 67+7*math.sin(t*3), outline="#72558f")
    c.circle(667, 414, 59, "#d7bff5", "#f1e3ff")
    for i, h in enumerate((12, 22, 31, 19, 10)):
        x = 649+i*9
        c.line([(x, 393-h/2), (x, 393+h/2)], "#674398", 4)
    c.text(637, 425, "Jev", 29, "#442568", True)
    c.text(611, 512, "Causal audio" if stream else "One forward", 17, MUTED)
    c.text(630, 537, "updates" if stream else "pass", 17, MUTED)
    if 5.6 <= t < 6.4:
        c.circle(739+(t-5.6)/.8*29, 414, 4, WHITE)

    c.box((36, 677, 562, 725), "#d7baf8" if phase == 4 else "#433056", LILAC, radius=10)
    button = "Start streaming" if stream else "Run inference"
    if ready:
        button = "Streaming audio..." if stream else "Decision ready"
    elif phase == 4:
        button = "Running Jev..."
    c.text(57, 692, button, 20, "#38224f" if phase == 4 else WHITE, True)

    c.box((780, 186, 1244, 725), "#342445", "#8c6ca8")
    c.text(803, 206, "DECISION OUTPUT", 15, LILAC, True)
    c.text(803, 239, scene["title"], 19, MUTED)
    if not ready:
        c.text(803, 300, "Set up the request", 27, bold=True)
        c.wrapped(803, 351, "The selected head returns probabilities or a numerical rating.", 402, 20)
        c.text(803, 663, "Waiting for audio and task settings", 16, MUTED)
    elif stream:
        frames = scene["frames"]
        frame = frames[frame_index]
        p = frame["noul"]
        c.text(803, 291, "Speech detected" if p >= .5 else "No speech", 28, bold=True)
        c.text(803, 337, f"{p*100:.1f}%", 43, LILAC, True)
        c.text(1052, 353, f"t = {frame['time']:.2f} s", 16, MUTED)
        c.text(803, 398, "P(speech active)", 16, MUTED)
        c.box((803, 430, 1220, 593), "#251b33", LINE, radius=6)
        for level in (0, .5, 1):
            y = 579-level*133
            c.line([(822, y), (1201, y)], "#4e3b62")
        points = [(822+i/40*379, 579-f["noul"]*133) for i, f in enumerate(frames[:frame_index+1])]
        if len(points) > 1:
            c.line(points, LILAC, 3)
        c.circle(*points[-1], 4, WHITE)
        c.text(803, 605, "12.80 s", 14, MUTED)
        c.text(1165, 605, "19.20 s", 14, MUTED)
        c.text(803, 650, "task: noul  /  streaming: true", 17, LILAC)
        c.text(803, 683, "A new decision every 160 ms", 17, MUTED)
    else:
        r = scene["result"]
        if index == 0:
            c.box((803, 282, 1220, 376), "#4a3261", "#b18ad8")
            c.text(821, 302, "B", 43, LILAC, True)
            c.wrapped(875, 303, r["choice"][4:], 326, 22, 29)
            probabilities = list(r["probabilities"].values())
            labels = list("ABCD")
        elif index == 1:
            c.text(803, 287, "Same speaker", 29, bold=True)
            c.text(803, 333, f"{r['noul']*100:.4f}%", 40, LILAC, True)
            probabilities, labels = [r["noul"], 1-r["noul"]], ["true", "false"]
        else:
            c.text(803, 287, f"{r['mapped_score']:.3f} / 5", 42, LILAC, True)
            c.text(803, 349, "Expected rating on the supplied scale", 17, MUTED)
            probabilities = list(r["probabilities"].values())
            labels = [str(i+1) for i in range(5)]
        c.text(803, 399, "Level probabilities" if index == 2 else "Candidate probabilities" if index == 0 else "Proposition probabilities", 18, MUTED)
        for i, (label, p) in enumerate(zip(labels, probabilities)):
            y = 444+i*45
            c.text(803, y, label, 17, LILAC, True)
            c.box((862, y+3, 1102, y+17), "#251b33", "#251b33", radius=5)
            if p > .002:
                c.box((862, y+3, 862+240*p, y+17), LILAC, LILAC, radius=5)
            c.text(1115, y, f"{p*100:.4f}%", 16, WHITE if p == max(probabilities) else MUTED)
        c.text(803, 682, "Example decision output", 16, MUTED)

    stages = ("1  Select type", "2  Write prompt", "3  Define answers", "4  Add audio", "5  Decide")
    for i, label in enumerate(stages):
        x = 36+i*244
        c.box((x, 755, x+232, 796), "#4c3465" if phase == i else PANEL,
              LILAC if phase == i else LINE, radius=9)
        c.text(x+13, 768, label, 17, WHITE if phase == i else MUTED, phase == i)
    c.text(36, 820, "Task examples · Click the README image to hear the samples", 14, MUTED)
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-dir", type=Path)
    parser.add_argument("--preview-dir", type=Path)
    args = parser.parse_args()
    folders = ([args.font_dir] if args.font_dir else []) + [Path(p) for p in (
        "/Library/Fonts", "/usr/share/fonts/truetype/dejavu",
        "/System/Library/Fonts/Supplemental", "C:/Windows/Fonts")]
    fonts = []
    for names in (("AlibabaSans-Regular.otf", "DejaVuSans.ttf", "Arial.ttf", "arial.ttf"),
                  ("AlibabaSans-Bold.otf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf")):
        found = next((str(p/name) for p in folders for name in names if (p/name).exists()), None)
        if found is None:
            parser.error("Supply --font-dir containing Alibaba Sans, DejaVu Sans, or Arial.")
        fonts.append(found)
    scenes = json.loads((ASSETS/"decision-demo.json").read_text())["scenes"]
    preview = render(scenes[0], 0, 6.4, fonts)
    preview.save(ASSETS/"decision-demo.png")
    palette = preview.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    images, durations = [], []

    def append(image, duration):
        images.append(image.quantize(palette=palette, dither=Image.Dither.NONE))
        durations.append(duration)

    append(preview, 800)
    for index, scene in enumerate(scenes):
        for tick in range(80):
            append(render(scene, index, tick*.08, fonts), 80)
        if scene["task"] == "streaming":
            for tick in range(len(scene["frames"])):
                append(render(scene, index, 6.4+tick*.16, fonts), 160)
        else:
            append(render(scene, index, 6.4, fonts), 2800)
        if args.preview_dir:
            args.preview_dir.mkdir(parents=True, exist_ok=True)
            render(scene, index, 12.8 if index == 3 else 6.4, fonts).save(args.preview_dir/f"{scene['task']}.png")
        print(f"Rendered {TABS[index]}", flush=True)
    images[0].save(ASSETS/"decision-demo.gif", save_all=True, append_images=images[1:],
                   duration=durations, loop=0, optimize=True, disposal=1)
    print(f"Saved {len(images)} frames, {sum(durations)/1000:.2f} seconds")


if __name__ == "__main__":
    main()
