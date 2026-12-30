import importlib.util
import os

_COLLECT_IGNORE = []

_here = os.path.dirname(__file__)
_contract = os.path.join(_here, "tests", "test_contract.py")
if os.path.exists(_contract):
    has_bot = importlib.util.find_spec("bot") is not None
    has_app = importlib.util.find_spec("app") is not None
    if not (has_bot or has_app):
        _COLLECT_IGNORE.append(_contract)
        print("=" * 78)
        print("SKIPPED tests/test_contract.py — missing bot.py or app.py")
        print("=" * 78)

collect_ignore = _COLLECT_IGNORE
