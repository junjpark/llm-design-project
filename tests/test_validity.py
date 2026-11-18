"""Self-check for the broken count and link coverage in src/validity.py. Run from the repo root: python -m tests.test_validity"""
from src.validity import broken_count, link_coverage

rated = {("a", "1"), ("a", "2"), ("b", "1")}
broken = {("a", "2"), ("b", "1")}
assert broken_count("a", ["1", "2"], rated, broken, set()) == 1
assert broken_count("b", ["1", "2"], rated, broken, set()) is None  # page 2 of set b was never rated
assert broken_count("b", ["1", "2"], rated, broken, {"2"}) == 2  # a refused page is broken without a rating
assert broken_count("a", ["1", "2"], rated, broken, {"2"}) == 1  # refused and rated broken counts once
page = "<!DOCTYPE html>\n<!--\nLinks: Home, About\n-->\n<html><head><title>About</title><style>.Home{}</style></head><body><a>Home</a>  <p>our  menu</p></body></html>"
assert link_coverage(page, ["Home", "About"]) == 0.5  # About is only in the comment and the head
assert link_coverage(page, ["Our menu"]) == 1  # case and spacing do not matter
assert link_coverage(page, []) is None
print("all checks passed")
