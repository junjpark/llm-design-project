"""Build the public data package: data/ without screenshots, as one .tar.gz plus a manifest.

Run from the repo root: .venv/bin/python scripts/pack_data.py OUT_DIR

Leaves out every .png (5.4 GB of screenshots and wireframes, needed only to re-render or re-rate), data/review/ (copies
of human pages for a rating that was never finished) and data/verify/ (pipeline self-check runs). Everything the
scoring scripts read is kept: pages, render and style records, vector files, rating files.
Writes OUT_DIR/llm-design-data.tar.gz (unpack at the repo root: tar xzf llm-design-data.tar.gz) and
OUT_DIR/MANIFEST.tsv (path, bytes, sha256 of every file; also inside the archive as data/MANIFEST.tsv).
"""
import hashlib, io, pathlib, sys, tarfile

SKIP_DIRS = {"data/review", "data/verify"}
SKIP_NAMES = {".DS_Store", "MANIFEST.tsv"}


def keep(p):
	rel = p.as_posix()
	return (p.is_file() and p.suffix.lower() != ".png" and p.name not in SKIP_NAMES
		and not any(rel == d or rel.startswith(d + "/") for d in SKIP_DIRS))


out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in pathlib.Path("data").rglob("*") if keep(p))
rows = ["path\tbytes\tsha256"] + [f"{p.as_posix()}\t{p.stat().st_size}\t{hashlib.sha256(p.read_bytes()).hexdigest()}" for p in files]
manifest = ("\n".join(rows) + "\n").encode()
(out / "MANIFEST.tsv").write_bytes(manifest)
with tarfile.open(out / "llm-design-data.tar.gz", "w:gz") as tar:
	for p in files:
		tar.add(p, recursive=False)
	info = tarfile.TarInfo("data/MANIFEST.tsv")
	info.size = len(manifest)
	tar.addfile(info, io.BytesIO(manifest))
total = sum(p.stat().st_size for p in files)
size = (out / "llm-design-data.tar.gz").stat().st_size
digest = hashlib.sha256((out / "llm-design-data.tar.gz").read_bytes()).hexdigest()
print(f"{len(files)} files, {total / 1e6:.0f} MB unpacked, archive {size / 1e6:.0f} MB, sha256 {digest}")
