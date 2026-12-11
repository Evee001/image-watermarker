# Watermark Studio

Add a logo or text watermark to your photos, right in the browser. Your images are never uploaded.

**Live demo:** https://image-watermarker-enoch.vercel.app

## Features

- Load a photo (or drag and drop it) and a logo, or type a text watermark and pick its colour
- Sliders for size, opacity and position, with a live preview at full resolution
- Tile the mark across the whole image
- Download as PNG or JPG

## From desktop to browser

This started as a Python CustomTkinter + Pillow app ([`desktop/watermark_app.py`](desktop/watermark_app.py)). The browser version uses the Canvas API to do the same compositing, so it works on any device. Run the original with `pip install customtkinter pillow` and `python desktop/watermark_app.py`.
