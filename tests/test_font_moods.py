"""Self-check for src/font_moods.py. Run from the repo root: python -m tests.test_font_moods
Small temp rater folders: an agreeing mood is kept with the mean score, a disagreeing one is dropped, shape rows are
averaged, the check against Google skips anchors, and bad inputs exit with a clear error."""
import contextlib, csv, io, json, pathlib, sys, tempfile
import numpy as np
from src import font_moods as fm

assert fm.ranks(np.array([5, 1, 5, 3])).tolist() == [3.5, 1, 3.5, 2]
assert abs(fm.spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1) < 1e-12 and abs(fm.spearman([1, 2, 3, 4], [4, 3, 2, 1]) + 1) < 1e-12
assert np.isnan(fm.spearman([1, 2, 3], [5, 5, 5])) and np.isnan(fm.spearman([1, 2], [1, 2]))

MOODS = ["/Expressive/Calm", "/Expressive/Loud", "/Expressive/Vintage"]
FAMS = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta"]
CALM = [10, 20, 30, 40, 50, 60]
HEAD = "family,confidence,Calm,Loud,Vintage\n"


def moods_csv(calm, loud, vint):
	return HEAD + "".join(f"{f},80,{c},{l},{v}\n" for f, c, l, v in zip(FAMS, calm, loud, vint))


with tempfile.TemporaryDirectory() as d:
	d = pathlib.Path(d)
	for r in ("r1", "r2"):
		(d / r).mkdir()
	# Calm: raters agree (rank-equal); Loud: they disagree (reversed); Vintage: agree with ties
	(d / "r1" / "moods.csv").write_text(moods_csv(CALM, [10, 20, 30, 40, 50, 60], [0, 0, 10, 10, 20, 20]))
	(d / "r2" / "moods.csv").write_text(moods_csv([11, 21, 31, 41, 51, 61], [60, 50, 40, 30, 20, 10], [0, 0, 11, 11, 21, 21]))
	(d / "r1" / "shape.csv").write_text("family,tag,score\nalpha,/Sans/Humanist,80\nalpha,/Theme/Techno,10\nbeta,/Serif/Old,50\nonly1,/Sans/Geometric,5\n")
	(d / "r2" / "shape.csv").write_text("family,tag,score\nalpha,/Sans/Humanist,60\nalpha,/Serif/Old,20\nbeta,/Serif/Old,51\nonly2,/Sans/Geometric,5\n")
	(d / "meta.json").write_text(json.dumps({"moods": MOODS, "anchors": ["zeta"], "shape_tags": ["/Sans/Humanist"]}))
	g = d / "google.csv"  # Google rates Calm for all but gamma, Loud for alpha..delta; zeta is an anchor; an axis row and a non-mood row are ignored
	g.write_text("".join(f"{f},,/Expressive/Calm,{c}\n" for f, c in zip(FAMS, CALM) if f != "gamma")
		+ "".join(f"{f},,/Expressive/Loud,{c}\n" for f, c in zip(FAMS[:4], [1, 2, 3, 4]))
		+ "alpha,wght@400,/Expressive/Vintage,99\nalpha,,/Sans/Humanist,50\n")
	old, fm.GOOGLE_FILE = fm.GOOGLE_FILE, g
	args = (d / "r1", d / "r2", d / "meta.json", d / "moods.csv", d / "shape.csv")
	try:
		out = io.StringIO()
		with contextlib.redirect_stdout(out):
			fm.merge(*args)
		text = out.getvalue()
		rows = list(csv.reader(open(d / "moods.csv")))
		assert rows[0] == ["family", "Calm", "Vintage"], rows[0]  # Loud (rho -1) is dropped
		assert rows[1] == ["alpha", "10.5", "0"] and rows[5] == ["gamma", "30.5", "10.5"] and len(rows) == 7, rows
		shape = list(csv.reader(open(d / "shape.csv")))
		assert shape == [["alpha", "", "/Sans/Humanist", "70"], ["alpha", "", "/Serif/Old", "10"], ["alpha", "", "/Theme/Techno", "5"], ["beta", "", "/Serif/Old", "50.5"]], shape
		line = {l.split()[0]: l.split() for l in text.splitlines() if l.split()[:1] in (["Calm"], ["Loud"], ["Vintage"])}
		assert line["Calm"][1] == "1.000" and line["Calm"][2] == "kept" and line["Calm"][3:5] == ["4", "1.000"], line["Calm"]  # n: alpha, beta, delta, epsilon (gamma unrated, zeta anchor)
		assert line["Loud"][1] == "-1.000" and line["Loud"][2] == "dropped" and line["Loud"][3] == "4", line["Loud"]
		assert line["Vintage"][2] == "kept" and line["Vintage"][3] == "0" and line["Vintage"][4] == "nan", line["Vintage"]  # Google has no plain Vintage rows
		assert "2 of 3 moods kept" in text and "median over moods" in text and "shape: 2 families" in text, text

		# the CLI reaches the same code
		sys.argv = ["font_moods", "merge", "--r1", str(d / "r1"), "--r2", str(d / "r2"), "--meta", str(d / "meta.json"), "--out-moods", str(d / "m2.csv"), "--out-shape", str(d / "s2.csv")]
		with contextlib.redirect_stdout(io.StringIO()):
			fm.main()
		assert (d / "m2.csv").read_text() == (d / "moods.csv").read_text() and (d / "s2.csv").exists()

		def fails(want, **files):
			saved = {k: (d / k).read_text() for k in files}
			for k, v in files.items():
				(d / k).write_text(v)
			try:
				with contextlib.redirect_stdout(io.StringIO()):
					fm.merge(*args)
				raise AssertionError(f"accepted bad input: {want}")
			except SystemExit as e:
				assert want in str(e), (want, e)
			finally:
				for k, v in saved.items():
					(d / k).write_text(v)

		good = (d / "r1" / "moods.csv").read_text()
		fails("family sets differ", **{"r2/moods.csv": good.replace("zeta", "eta")})
		fails("zeta", **{"r2/moods.csv": good.replace("zeta", "eta")})
		fails("missing ['Vintage']", **{"r2/moods.csv": good.replace(",Vintage", ",Other")})
		fails("moods.csv:3", **{"r1/moods.csv": good.replace("beta,80,20", "beta,80,101")})
		fails("moods.csv:3", **{"r1/moods.csv": good.replace("beta,80,20", "beta,80,-1")})
		fails("moods.csv:3", **{"r1/moods.csv": good.replace("beta,80,20", "beta,80,20.5")})
		fails("moods.csv:3", **{"r1/moods.csv": good.replace("beta,80,20,20", "beta,80,20")})
		fails("appears twice", **{"r1/moods.csv": good + "alpha,80,1,1,1\n"})
		fails("shape.csv:2", **{"r1/shape.csv": "family,tag,score\nalpha,/Sans/Humanist,high\n"})
	finally:
		fm.GOOGLE_FILE = old
print("all checks passed")
