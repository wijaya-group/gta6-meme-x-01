#!/usr/bin/env python3
"""Derive ghost-nodisc.png from the official make.fun ghost asset (ghost-1024.png).

The official asset is the ghost on a magenta disc. The disc is removed with two
connected-component floods so the ghost itself stands in the meme scene:
  1. ghost body: white/black pixels connected to the body centre;
  2. the coin: white/magenta pixels connected to the coin centre, sealed off
     from the disc by the coin's own black ring.
Deterministic: same input -> same output.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

ENTRY = "/home/hatch/workspace/makefun/entries/gta6-meme-x-01"

def main():
    im = Image.open(f"{ENTRY}/ghost-1024.png").convert("RGBA")
    a = np.array(im).astype(np.int16)
    r, g, b, alpha = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    white = (r > 235) & (g > 235) & (b > 235)
    nearblack = (r < 60) & (g < 60) & (b < 60)
    magenta = (r > 140) & (g < 120) & (b > 80) & (b < 210) & ((r - g) > 60) & ((b - g) > 30)
    opaque = alpha > 10
    lab1, _ = ndimage.label((white | nearblack) & opaque)
    keep = lab1 == lab1[512, 512]
    lab2, _ = ndimage.label((white | magenta) & opaque)
    keep |= lab2 == lab2[441, 793]
    a[..., 3] = np.where(keep, alpha, 0).astype(np.uint8)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(f"{ENTRY}/ghost-nodisc.png")
    print("wrote ghost-nodisc.png")

if __name__ == "__main__":
    main()
