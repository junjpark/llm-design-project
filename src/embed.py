"""Embed wireframes with DINOv2, so pages with similar layouts get similar vectors.

Usage:
	python -m src.embed --renders data/renders/human
Reads <id>_wf.png from a render folder (src/render.py) and writes embeddings.npz there: ids and a matrix of
unit-length vectors, one row per page. Pages that failed to render have no wireframe and are left out.

The model is DINOv2 ViT-S/14 (facebook/dinov2-small, about 21M parameters). Each 1280 x 2048 wireframe is
resized to 224 x 364, keeping its shape (both sides are multiples of the 14 px patch), and the model's
pooled class-token output is the page's vector."""
import argparse, json, pathlib
import numpy as np
import torch
from PIL import Image
from transformers import AutoModel

MODEL = "facebook/dinov2-small"
SIZE = (224, 364)  # width, height: 16 x 26 patches of 14 px, close to the 1280 x 2048 shape
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])  # the ImageNet values DINOv2 was trained with


def device():
	return "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"


def load_model():
	return AutoModel.from_pretrained(MODEL).eval().to(device())


def pixels(path):
	img = np.asarray(Image.open(path).convert("RGB").resize(SIZE, Image.Resampling.BICUBIC), dtype=np.float32) / 255
	return torch.from_numpy(((img - MEAN) / STD).transpose(2, 0, 1).astype(np.float32))


@torch.no_grad()
def embed_paths(model, paths, batch=16):
	out = []
	for i in range(0, len(paths), batch):
		x = torch.stack([pixels(p) for p in paths[i:i + batch]]).to(device())
		v = model(pixel_values=x).pooler_output
		out.append(torch.nn.functional.normalize(v, dim=1).cpu().numpy())
	return np.concatenate(out)


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument("--renders", required=True)
	a = ap.parse_args()
	d = pathlib.Path(a.renders)
	rows = [json.loads(l) for l in open(d / "render.jsonl")]
	ids = [r["id"] for r in rows if (d / f"{r['id']}_wf.png").exists()]
	vecs = embed_paths(load_model(), [d / f"{i}_wf.png" for i in ids])
	np.savez(d / "embeddings.npz", ids=np.array(ids), vecs=vecs)
	print(f"{d}: {len(ids)} wireframes embedded, {vecs.shape[1]} numbers each ({len(rows) - len(ids)} without a wireframe)")


if __name__ == "__main__":
	main()
