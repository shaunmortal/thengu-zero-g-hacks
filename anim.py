"""~21 s explainer video: orbit, climb-and-lock sequence, pawl catch, physics card.
1. .venv/bin/python thengu/blender/scene_export.py          (writes the storyboard into shots.json)
2. Blender -b --factory-startup -P thengu/blender/render_blender.py -- video
3. .venv/bin/python thengu/anim.py                          (captions + cards -> video/THENGU_demo.mp4)"""
import json
import math
import pathlib
import subprocess

from PIL import Image, ImageDraw, ImageFont

import model as m
import render as r

FPS, SIZE = 30, (1280, 720)
HERE = pathlib.Path(__file__).parent
OUT = HERE / "video"
FRAMES = HERE / "blender" / "video_frames"
FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 30)
SMALL = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
TILT = m.jam_angle_deg()


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def storyboard():
    """One dict per 3D frame: camera, upper/lower collar (z, tilt), load state, captions."""
    hi, lo = r.HIGH_Z, r.LOW_Z
    near = ((140, -540, 400), (30, 0, 115))
    sb = []

    def add(cam, up, low, text, sub, load_on=True, lift=0.0):
        sb.append({"cam": cam, "up": up, "lo": low, "load_on": load_on, "lift": lift, "text": text, "sub": sub})

    for i in range(4 * FPS):
        ang = math.radians(-48 + 70 * ease(i / (4 * FPS)))
        add(((30 + 500 * math.cos(ang), 500 * math.sin(ang), 420), (30, 0, 108)), (hi, TILT), (lo, TILT),
            "A collar that grips harder the heavier it gets", "1 kg hanging from an all-printed collar on a smooth pole")
    for i in range(2 * FPS):
        add(near, (hi - 60 + 60 * ease(i / (2 * FPS)), 0), (lo, TILT),
            "1  Unloaded and level: it slides up freely", "0.8 mm clearance all round", load_on=False)
    for i in range(int(2.5 * FPS)):
        t = i / (2.5 * FPS)
        add(near, (hi, TILT * ease((t - 0.4) / 0.6)), (lo, TILT),
            "2  Hang a load: the collar tips 5° and two edges bite", f"tilt shown to scale: {TILT:.1f}°",
            lift=40 * (1 - ease(t / 0.4)))
    for i in range(2 * FPS):
        add(near, (hi, TILT), (lo, TILT),
            "3  Locked. More weight = more grip", "holds whenever arm reach e ≥ h / 2μ, whatever the load")
    for i in range(3 * FPS):
        t = i / (3 * FPS)
        tilt = TILT * (1 - ease(t / 0.2)) if t < 0.5 else TILT * ease((t - 0.8) / 0.2)
        add(near, (hi, TILT), (lo + 40 * ease((t - 0.2) / 0.6), tilt),
            "4  Inchworm: free the other collar, move it up, load it", "a climber's hands and feet do this on a real palm")

    # 5. friction fails (wet bark): the printed pawl drops onto the next leaf-scar ledge
    side = ((-170, -430, 290), (-5, 0, 170))
    catch = catch_height(m.BASE_T + 168)
    q1, q2 = "5  Wet bark and friction fails? It still can't fall.", "the printed pawl lands on the next leaf scar"
    for i in range(int(0.8 * FPS)):
        add(side, (catch + 10, TILT), (lo + 40, TILT), q1, "a second, independent load path")
    for i in range(int(0.5 * FPS)):
        add(side, (catch + 10 - 10 * (i / (0.5 * FPS)) ** 2, TILT), (lo + 40, TILT), q1, "a second, independent load path")
    for i in range(int(0.3 * FPS)):
        add(side, (catch + 0.8 * math.sin(math.pi * i / (0.3 * FPS)), TILT), (lo + 40, TILT), q1, q2)
    for i in range(int(1.6 * FPS)):
        add(side, (catch, TILT), (lo + 40, TILT), q1 if i < 10 else "Caught: flat tooth on an upward ledge",
            f"pawl arrest capacity ~{m.pawl_numbers()['catch']:.0f} N, 5x the design load")
    return sb


def catch_height(ledge_z):
    """Collar centre height at which the pawl tooth's flat underside sits on a ledge (collar at the jam tilt)."""
    a = math.radians(m.PAWL_TIP + m.TOOTH_W / 2)
    x = (m.BORE_R - m.TOOTH_P / 2) * math.cos(a)
    t = math.radians(TILT)
    return ledge_z - (-x * math.sin(t) + (m.TOOTH_Z - m.H / 2) * math.cos(t))


def caption(img, text, sub=None):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, SIZE[1] - 92, SIZE[0], SIZE[1]), fill=(20, 20, 22, 205))
    d.text((36, SIZE[1] - 80), text, font=FONT, fill=(255, 255, 255))
    if sub:
        d.text((36, SIZE[1] - 40), sub, font=SMALL, fill=(240, 150, 60))
    d.text((SIZE[0] - 250, 22), "THENGU · Zero-G Hacks", font=SMALL, fill=(60, 60, 64))
    return img


def card(image, title):
    canvas = Image.new("RGB", SIZE, (255, 255, 255))
    pic = Image.open(image).convert("RGB")
    pic.thumbnail((SIZE[0] - 40, SIZE[1] - 90))
    canvas.paste(pic, ((SIZE[0] - pic.width) // 2, 70))
    ImageDraw.Draw(canvas).text((36, 20), title, font=FONT, fill=(30, 30, 32))
    return canvas


def main():
    OUT.mkdir(exist_ok=True)
    sb = json.loads((HERE / "blender" / "shots.json").read_text())["video"]["frames"]
    final = FRAMES / "final"
    final.mkdir(parents=True, exist_ok=True)
    n = 0
    for i, f in enumerate(sb):
        caption(Image.open(FRAMES / f"f{i:05d}.png").convert("RGB"), f["text"], f["sub"]).save(final / f"f{n:05d}.png")
        n += 1
    for image, title, secs in (
        (r.IMG / "02_how_it_locks.png", "Why it can't slip: the load cancels out of the lock condition", 3),
        (r.IMG / "10_pawl_how.png", "Backup: a printed ratchet pawl catches the next leaf scar", 2.5),
        (r.IMG / "13_climbing_kit.png", "Climbing kit: hand grip + foot stirrup, tool-free T-bar slot", 2),
        (r.IMG / "12_pvc_pipe_use.png", "Useful today: no-drill hanger on 50 mm PVC pipe (40-75 mm sizes)", 2),
        (r.IMG / "01_hero.png", "THENGU · fully 3D-printed · no screws, glue or tape", 1.5),
    ):
        still = card(image, title)
        for _ in range(int(secs * FPS)):
            still.save(final / f"f{n:05d}.png")
            n += 1
    out = OUT / "THENGU_demo.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(final / "f%05d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)],
        check=True,
    )
    print(f"wrote {out.name}: {n / FPS:.1f} s")


if __name__ == "__main__":
    main()
