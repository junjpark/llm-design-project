"""Self-check for the gate 1 page check in src/path2_gates.py. Run from the repo root: python -m tests.test_path2_gates"""
from src.path2_gates import mechanics_ok

prompt = "<!DOCTYPE html>\n<!--\nA brief.\n-->\n<html>\n"
assert mechanics_ok(prompt, prompt + "<body>hi</body></html>", "stop")
assert not mechanics_ok(prompt, "<html>\n<body>hi</body></html>", "stop")  # the prompt was not glued on
assert not mechanics_ok(prompt, prompt + "<body>a</body></html>\n<!DOCTYPE html><html>b</html>", "stop")  # ran into a second page
assert not mechanics_ok(prompt, prompt + "<body>hi</body>", "stop")  # stopped without </html>
assert mechanics_ok(prompt, prompt + "<body>cut off", "length")  # a cut-off page is gate 2's business
print("all checks passed")
