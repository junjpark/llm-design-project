"""Self-check for src/agent_briefs.py. Run from the repo root: python -m tests.test_agent_briefs"""
import yaml
from src.agent_briefs import choose, valid
from src.write_briefs import layout_regex

rx = layout_regex(yaml.safe_load(open("configs/briefs_llama.yaml"))["layout_words"])
good = {"page_type": "single item", "purpose": "p", "main_item": "m", "content": ["a"], "links": ["Home"], "brief": "A page."}
leaky = dict(good, brief="A modern page.")
assert not valid(dict(good, page_type="blog")) and not valid({**good, "extra": 1})
assert choose([], rx, "x") is None
assert choose([good], rx, "x")[1:] == (1, "clean")
assert choose([leaky, good], rx, "x")[1:] == (2, "retried")
assert choose([leaky], rx, "x")[2] == "failed"
assert choose([leaky], rx, "a modern site")[2] == "clean"  # a word from the page text is content
assert choose([dict(good, links=["sidebar"])], rx, "x")[0]["links"] == []
assert choose([dict(good, brief="An inviting page.")], rx, "x")[2] == "failed"  # the import's --keep handles reviewed hits
print("all checks passed")
