#!/usr/bin/env python3
"""Render each evolved species: a growth/grazing GIF, a still, and a contact sheet of all species."""
import glob
import json
import sys

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw

import grazer_lab as gl

SCALE = 6


def frame_img(fr, label):
    F, T, S = fr["F"], np.clip(fr["T"], 0, 1), fr["S"]
    rgb = np.zeros(F.shape + (3,))
    soil = np.stack([0.18 + 0.25 * S, 0.12 + 0.15 * S, 0.08 + 0.05 * S], -1)
    rgb = soil
    rgb = rgb * (1 - T[..., None] * 0.6) + T[..., None] * 0.6 * np.array([0.55, 0.35, 0.15])
    flora = np.array([0.25, 0.85, 0.45])
    rgb = rgb * (1 - F[..., None]) + flora * F[..., None]
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((gl.G * SCALE, gl.G * SCALE), Image.NEAREST)
    d = ImageDraw.Draw(img)
    for x, y, z, a in zip(fr["x"], fr["y"], fr["z"], fr["alive"]):
        if not a:
            continue
        px, py = x * SCALE, y * SCALE
        col = (255, 240, 200) if z < 0.5 else (230, 80, 60)
        r = 2.5 if z < 0.5 else 1.8
        d.ellipse([px - r, py - r, px + r, py + r], fill=col)
    d.rectangle([0, 0, gl.G * SCALE, 14], fill=(0, 0, 0))
    d.text((4, 2), label, fill=(255, 255, 255))
    return img


def render(js, outdir):
    r = json.load(open(js))
    name = r["species"]
    genome = (r["hidden"], tuple(r["genome"]))
    _, frames = gl.run_episode(name, genome, 101, record=True)
    imgs = [frame_img(f, f"{name}  t={i*2}") for i, f in enumerate(frames)]
    imageio.mimsave(f"{outdir}/{name}.gif", [np.array(i) for i in imgs], duration=0.08, loop=0)
    imgs[-1].save(f"{outdir}/{name}_final.png")
    return imgs[-1]


if __name__ == "__main__":
    src, outdir = sys.argv[1], sys.argv[2]
    stills = [render(js, outdir) for js in sorted(glob.glob(f"{src}/*.json"))]
    if stills:
        cols = 4
        rows = (len(stills) + cols - 1) // cols
        w, h = stills[0].size
        sheet = Image.new("RGB", (cols * w, rows * h))
        for i, s in enumerate(stills):
            sheet.paste(s, ((i % cols) * w, (i // cols) * h))
        sheet.save(f"{outdir}/contact_sheet.png")
