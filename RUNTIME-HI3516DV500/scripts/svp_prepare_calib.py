"""Letterbox calibration images to 640x640 PNG and write the ATC image list."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

IMGSZ = 640
PAD = 114


def prepare(source, destination, imgsz=IMGSZ, limit=64):
    images = sorted(path for path in Path(source).iterdir()
                    if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not images:
        raise ValueError("SVP INT8 需要校准图片")
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    entries = []
    for index, path in enumerate(images[:limit]):
        with Image.open(path) as decoded:
            image = decoded.convert("RGB")
        width, height = image.size
        scale = imgsz / max(width, height)
        resized = (max(1, round(width * scale)), max(1, round(height * scale)))
        canvas = np.full((imgsz, imgsz, 3), PAD, np.uint8)
        top = (imgsz - resized[1]) // 2
        left = (imgsz - resized[0]) // 2
        canvas[top:top + resized[1], left:left + resized[0]] = np.asarray(image.resize(resized, Image.BILINEAR))
        target = out / f"sample_{index:03d}.png"
        Image.fromarray(canvas).save(target)
        entries.append(str(target.resolve()))
    listing = out / "images.txt"
    listing.write_text("\n".join(entries) + "\n", encoding="utf-8")
    return listing, len(entries)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument("--imgsz", type=int, default=IMGSZ)
    args = parser.parse_args()
    listing, count = prepare(args.source, args.destination, args.imgsz)
    print(f"{listing} {count}")


if __name__ == "__main__":
    main()
