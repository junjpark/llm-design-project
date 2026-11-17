"""Tile rendered pages into one image to check by eye: one row per page id, one column per image.

Usage:
	python -m src.contact_sheet --out sheet.png --col "Human=data/renders/human/{id}.png" \
		--col "Human wireframe=data/renders/human/{id}_wf.png" --ids 341,1800
Each --col is a label and a path pattern with {id}. Without --ids, the ids are the pages in the first column's folder."""
import argparse, pathlib, re
from PIL import Image, ImageDraw

THUMB = (256, 410)  # 1280 x 2048 scaled by 0.2
PAD, HEAD = 12, 28


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--out", required=True)
	ap.add_argument("--col", action="append", required=True, help='"Label=path/with/{id}.png"')
	ap.add_argument("--ids")
	a = ap.parse_args()
	cols = [c.split("=", 1) for c in a.col]
	if a.ids:
		ids = a.ids.split(",")
	else:
		first = pathlib.Path(cols[0][1])
		rx = re.compile(re.escape(first.name).replace(re.escape("{id}"), "(.+)") + "$")
		ids = sorted((m.group(1) for p in first.parent.iterdir() if (m := rx.match(p.name))), key=lambda s: (len(s), s))

	w = PAD + len(cols) * (THUMB[0] + PAD)
	h = HEAD + len(ids) * (THUMB[1] + HEAD + PAD)
	sheet = Image.new("RGB", (w, h), "white")
	draw = ImageDraw.Draw(sheet)
	for j, (label, _) in enumerate(cols):
		draw.text((PAD + j * (THUMB[0] + PAD), 8), label, fill="black")
	for i, pid in enumerate(ids):
		y = HEAD + i * (THUMB[1] + HEAD + PAD)
		draw.text((PAD, y + 6), f"page {pid}", fill="black")
		for j, (_, pattern) in enumerate(cols):
			x = PAD + j * (THUMB[0] + PAD)
			path = pathlib.Path(pattern.replace("{id}", pid))
			if path.exists():
				sheet.paste(Image.open(path).convert("RGB").resize(THUMB), (x, y + HEAD))
			else:
				draw.text((x + 8, y + HEAD + 8), "missing", fill="red")
			draw.rectangle([x - 1, y + HEAD - 1, x + THUMB[0], y + HEAD + THUMB[1]], outline="#999")
	sheet.save(a.out)
	print(f"wrote {a.out}: {len(ids)} rows x {len(cols)} columns")


if __name__ == "__main__":
	main()
