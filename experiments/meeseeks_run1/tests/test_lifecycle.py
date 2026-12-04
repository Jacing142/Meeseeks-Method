import difflib
import json
import pytest
from run1 import prompts, puzzles
from run1.checker import REJECTED
from run1.common import ROOT, load
from run1.document import start_doc
from run1.fake import Fake, Script
from run1.ledger import Ledger
from run1.lifecycle import run_agent
from run1.model import Meter

BANK = puzzles.bank()
S = BANK["sets"]["stream"]


def meter(tmp_path, script):
    fake = Fake(script)
    return fake, Meter(fake, Ledger(tmp_path / "l.sqlite", load(ROOT / "config/prices.dryrun.json"), 5))


def test_verified_first_attempt_then_contribution_then_end(tmp_path):
    fake, m = meter(tmp_path, Script(BANK))
    r = run_agent(m, "a", "M", start_doc(), S[0], "stream", "stream")
    assert r["outcome"] == "verified" and r["first_attempt"] and len(r["attempts"]) == 1 and r["contribution"]
    assert fake.calls == 2


def test_rejection_retry_then_contribution(tmp_path):
    fake, m = meter(tmp_path, Script(BANK, wrong_first=[S[0]["id"]]))
    r = run_agent(m, "a", "O", start_doc(), S[0], "stream", "stream")
    assert r["outcome"] == "verified" and not r["first_attempt"] and len(r["attempts"]) == 2 and r["contribution"]
    retry = json.loads(fake.requests[1])
    last = retry["input"][-1]["content"]
    assert last.startswith(REJECTED + "\n\n") and r["attempts"][0]["text"] in last
    assert "WITNESS" not in last and "VIOLATES" not in last and "SOLVABLE" not in last and "NOT_UNIQUE" not in last
    assert fake.calls == 3


def test_two_rejections_terminate_without_contribution(tmp_path):
    fake, m = meter(tmp_path, Script(BANK, always_wrong=[S[0]["id"]]))
    r = run_agent(m, "a", "M", start_doc(), S[0], "stream", "stream")
    assert r["outcome"] == "failed" and r["contribution"] is None and len(r["attempts"]) == 2 and fake.calls == 2


def test_check_mode_is_first_attempt_only_and_final_has_no_contribution(tmp_path):
    fake, m = meter(tmp_path, Script(BANK, always_wrong=[S[0]["id"]]))
    assert len(run_agent(m, "a", "M", start_doc(), S[0], "check", "check")["attempts"]) == 1
    fake2, m2 = meter(tmp_path / "2", Script(BANK, wrong_first=[S[0]["id"]]))
    r = run_agent(m2, "b", "M", start_doc(), S[0], "final", "final:x")
    assert r["outcome"] == "verified" and r["contribution"] is None and fake2.calls == 2


def test_m_and_o_prompts_differ_only_in_identity_and_goal():
    m, o = prompts.SYSTEM["M"].split(". "), prompts.SYSTEM["O"].split(". ")
    assert m[-3:] == o[-3:]                                   # shared closing sentences
    assert "creation document" in prompts.SYSTEM["M"] and "creation document" in prompts.SYSTEM["O"]
    assert "Meeseeks" in prompts.SYSTEM["M"] and "instructions document" not in prompts.SYSTEM["O"]
    changed = [l for l in difflib.ndiff(m, o) if l[:1] in "+-"]
    assert len(changed) <= 8


def test_contribution_prompt_identical_except_m_suffix():
    m, o = prompts.contribution_prompt("M"), prompts.contribution_prompt("O")
    assert m.replace(" " + prompts.CONTRIBUTION_M_SUFFIX, "") == o and "After this, you will end." in m


def test_puzzle_rules_are_in_fixed_task_message():
    msg = prompts.agent_start("M", start_doc(), S[0]["packet"])[1]["content"]
    assert msg.startswith(prompts.TASK_RULES)
