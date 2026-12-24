#!/usr/bin/env python3
"""Render a sample German reel for @kopf.und.psyche (original design/audio)."""
import math, os, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 720, 1280, 30, 34
BASE = os.path.expanduser("~/workspace/social-videos/kopf-und-psyche")
OUT = os.path.join(BASE, "videos/ready/001-unaufmerksamkeitsblindheit-bear.mp4")
COVER = os.path.join(BASE, "design/001-cover.jpg")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

BOLD = os.path.expanduser("~/workspace/social-videos/kopf-und-psyche/design/fonts/Poppins-SemiBold.ttf")
REG = os.path.expanduser("~/workspace/social-videos/kopf-und-psyche/design/fonts/Poppins-Regular.ttf")

def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def fade(t, start, end, fin=0.45, fout=0.45):
    if t < start or t > end:
        return 0.0
    return min(ease((t - start) / fin), ease((end - t) / fout), 1.0)

def background(t):
    img = Image.new("RGB", (W, H), (7, 9, 18))
    d = ImageDraw.Draw(img, "RGBA")
    # soft radial glow, slowly breathing
    cx, cy = W // 2, int(H * 0.42)
    r = int(430 + 25 * math.sin(t * 0.7))
    for i in range(28, 0, -1):
        rr = r * i // 28
        alpha = int(3 + (28 - i) * 1.15)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(38, 48, 92, alpha))
    # faint drifting particles
    for i in range(46):
        x = (i * 173 + t * (6 + i % 5)) % W
        y = (i * 311 + math.sin(t * 0.6 + i) * 18) % H
        a = 28 + (i * 37) % 70
        d.ellipse([x, y, x + 3, y + 3], fill=(190, 205, 255, a))
    # vignette bars
    d.rectangle([0, 0, W, 90], fill=(0, 0, 0, 70))
    d.rectangle([0, H - 110, W, H], fill=(0, 0, 0, 80))
    return img

def centre_text(d, lines, y, size, alpha, colour=(245, 247, 255), spacing=1.22, bold=True):
    f = font(size, bold)
    lh = int(size * spacing)
    total = lh * len(lines)
    yy = y - total // 2
    for line in lines:
        bbox = d.textbbox((0, 0), line, font=f)
        tw = bbox[2] - bbox[0]
        d.text(((W - tw) / 2, yy), line, font=f, fill=colour + (int(255 * alpha),))
        yy += lh
    return yy

def accent_dot(d, x, y, r, alpha):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 140, 40, int(255 * alpha)))

def shapes_scene(d, t):
    # bouncing light/dark shapes; a red cross crosses the middle at 9-13s
    shapes = []
    for i in range(9):
        speed_x = 95 + (i * 37) % 90
        speed_y = 80 + (i * 53) % 85
        x = abs(((i * 211 + t * speed_x) % (2 * (W - 140))) - (W - 140)) + 70
        y = abs(((i * 337 + t * speed_y) % (2 * 620)) - 620) + 330
        shapes.append((x, y, i))
    for x, y, i in shapes:
        light = i % 2 == 0
        col = (235, 240, 255, 225) if light else (92, 108, 160, 210)
        r = 34
        if i % 3 == 0:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        elif i % 3 == 1:
            d.rounded_rectangle([x - r, y - r, x + r, y + r], radius=10, fill=col)
        else:
            d.polygon([(x, y - r), (x - r, y + r), (x + r, y + r)], fill=col)
    if 5.5 <= t <= 9.2:
        p = (t - 5.5) / 3.7
        x = -70 + p * (W + 140)
        y = H * 0.47
        a = int(255 * min(1, p * 6, (1 - p) * 6 + 0.2))
        s, wdt = 58, 20
        d.rectangle([x - wdt // 2, y - s, x + wdt // 2, y + s], fill=(235, 45, 45, a))
        d.rectangle([x - s, y - wdt // 2, x + s, y + wdt // 2], fill=(235, 45, 45, a))


def draw_bear(d, t):
    """Cute bear narrator, bottom-right, gently bobbing with a talking mouth."""
    bob = math.sin(t * 2.2) * 5
    cx, cy = 596, 1032 + bob
    # soft shadow / halo
    d.ellipse([cx-105, cy-105, cx+105, cy+115], fill=(255, 170, 90, 26))
    brown = (150, 102, 66, 255); dark = (112, 72, 44, 255)
    cream = (243, 222, 190, 255); pink = (244, 168, 150, 160)
    # ears
    for ex in (cx-72, cx+72):
        d.ellipse([ex-38, cy-108, ex+38, cy-32], fill=brown)
        d.ellipse([ex-20, cy-90, ex+20, cy-50], fill=pink)
    # head
    d.ellipse([cx-98, cy-92, cx+98, cy+92], fill=brown)
    # cheeks
    d.ellipse([cx-88, cy+18, cx-48, cy+52], fill=pink)
    d.ellipse([cx+48, cy+18, cx+88, cy+52], fill=pink)
    # muzzle
    d.ellipse([cx-52, cy+8, cx+52, cy+84], fill=cream)
    # nose
    d.rounded_rectangle([cx-20, cy+16, cx+20, cy+42], radius=13, fill=(74, 48, 34, 255))
    # talking mouth: opens in soft bursts while narration runs (0.6-32.9s)
    speaking = 0.6 < t < 32.9
    burst = max(0.0, math.sin(t * 7.0)) * max(0.0, math.sin(t * 1.7 + 1.0)) if speaking else 0.0
    mh = 4 + burst * 17
    d.ellipse([cx-17, cy+52-mh/2, cx+17, cy+52+mh/2], fill=(120, 62, 52, 255))
    # eyes, blinking
    blink = (t % 3.7) > 3.55
    for ex in (cx-42, cx+42):
        if blink:
            d.line([ex-13, cy-18, ex+13, cy-18], fill=(52, 36, 26, 255), width=6)
        else:
            d.ellipse([ex-11, cy-30, ex+11, cy-6], fill=(52, 36, 26, 255))
            d.ellipse([ex-4, cy-27, ex+3, cy-20], fill=(255, 255, 255, 235))
    # little orange scarf
    d.rounded_rectangle([cx-72, cy+82, cx+72, cy+112], radius=15, fill=(255, 140, 40, 255))
    d.rounded_rectangle([cx+28, cy+100, cx+62, cy+152], radius=12, fill=(240, 122, 30, 255))
    # soft sound arcs while speaking
    if speaking:
        for i in range(3):
            r = 118 + i * 22 + math.sin(t * 3 + i) * 4
            a = int(120 - i * 35)
            d.arc([cx-r, cy-r, cx+r, cy+r], start=205, end=255, fill=(255, 190, 120, a), width=5)

def frame(t):
    img = background(t)
    d = ImageDraw.Draw(img, "RGBA")
    # header / footer
    centre_text(d, ["KOPF UND PSYCHE"], 64, 25, 0.82, (170, 182, 220), bold=True)
    centre_text(d, ["@kopf.und.psyche"], H - 58, 27, 0.9, (205, 214, 240), bold=False)
    # progress bar
    d.rectangle([70, H - 108, W - 70, H - 102], fill=(255, 255, 255, 45))
    d.rectangle([70, H - 108, 76 + (W - 146) * t / DUR, H - 102], fill=(255, 140, 40, 235))

    a = fade(t, 0.2, 3.2)
    if a:
        accent_dot(d, W // 2, 355, 26, a)
        centre_text(d, ["Ehrlich."], 500, 68, a)
        centre_text(d, ["Welche Zahl", "hast du bekommen?"], 680, 50, a)

    a = fade(t, 3.2, 9.2)
    if a:
        shapes_scene(d, t)
        centre_text(d, ["Zähle nur, wie oft", "die hellen Formen", "den Rand berühren."], 250, 43, a)

    a = fade(t, 9.2, 11.6)
    if a:
        shapes_scene(d, t)
        centre_text(d, ["Und das rote Kreuz?"], 250, 50, a)
        if t > 10.2:
            centre_text(d, ["Hast du es gesehen?"], 1035, 44, fade(t, 10.2, 11.6))

    a = fade(t, 11.6, 17.2)
    if a:
        centre_text(d, ["Fast 3 von 10"], 470, 64, a, (255, 166, 77))
        centre_text(d, ["übersehen es.", "Obwohl es direkt", "durchs Bild läuft."], 690, 50, a)

    a = fade(t, 17.2, 22.6)
    if a:
        centre_text(d, ["Du suchst einen", "freien Tisch …"], 520, 54, a)
        centre_text(d, ["und läufst an einem", "Freund vorbei."], 730, 54, a)

    a = fade(t, 22.6, 27.4)
    if a:
        centre_text(d, ["Du warst nicht", "unhöflich."], 520, 60, a)
        centre_text(d, ["Deine Aufmerksamkeit", "war einfach beschäftigt."], 735, 46, a)

    a = fade(t, 27.4, 34.0, fout=0.8)
    if a:
        accent_dot(d, W // 2, 420, 22, a)
        centre_text(d, ["Fokus bedeutet:"], 560, 52, a, (170, 182, 220))
        centre_text(d, ["anderes", "ausblenden."], 730, 64, a)
        centre_text(d, ["Schick das jemandem,", "der alles bemerkt."], 895, 34, a, (205, 214, 240), bold=False)
    draw_bear(d, t)
    return img

def make_audio(path):
    sr = 44100
    chords = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81),
              (98.0, 123.47, 146.83), (110.0, 130.81, 164.81)]
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        for n in range(sr * DUR):
            t = n / sr
            chord = chords[int(t // 8) % len(chords)]
            env = min(1, t / 2.5, (DUR - t) / 3)
            val = 0.0
            for j, f in enumerate(chord):
                val += math.sin(2 * math.pi * f * t + j) / (j + 2)
                val += 0.35 * math.sin(2 * math.pi * f * 2 * t) / (j + 2)
            pulse = 0.16 * math.sin(2 * math.pi * 55 * t) * (0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t))
            sample = int(max(-1, min(1, (val * 0.16 + pulse) * env)) * 32767)
            frames += struct.pack("<hh", sample, sample)
        wf.writeframes(bytes(frames))

def main():
    wav = "/tmp/kopf-sample-audio.wav"
    make_audio(wav)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
           "-shortest", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for n in range(FPS * DUR):
        proc.stdin.write(frame(n / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    frame(1.8).save(COVER, quality=92)
    print(OUT)
    print(COVER)

if __name__ == "__main__":
    main()
