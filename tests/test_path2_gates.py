"""Self-check for the gate 1 page check in src/path2_gates.py. Run from the repo root: python -m tests.test_path2_gates"""
from src.path2_gates import mechanics_ok

prompt = "<!DOCTYPE html>\n<!--\nA brief.\n-->\n<html>\n"
assert mechanics_ok(prompt, prompt + "<body>hi</body></html>")
assert not mechanics_ok(prompt, "<html>\n<body>hi</body></html>")  # the prompt was not glued on
assert not mechanics_ok(prompt, prompt + "<body>a</body></html>\n<!DOCTYPE html><html>b</html>")  # ran into a second page
assert not mechanics_ok(prompt, prompt + "<body>a</body></html>\nand then more text")  # did not stop at </html>
assert mechanics_ok(prompt, prompt + "<body>cut off")  # cut off or ended by the model: gate 2's business
print("all checks passed")
