from datetime import datetime, timedelta
from types import SimpleNamespace as NS

from coach import AdaptiveBpmController, InsightsAgent, build_snapshot, rule_insights, trend_slope
from llm import LLMConfig


def test_controller_slows_on_low_accuracy():
    d = AdaptiveBpmController().decide(80, 50)
    assert d.changed and d.bpm < 80


def test_controller_speeds_up_only_below_target():
    c = AdaptiveBpmController()
    assert c.decide(80, 95, [95, 96], target_bpm=100).bpm == 81
    held = c.decide(100, 95, [95, 96], target_bpm=100)
    assert held.bpm == 100 and not held.changed


def test_controller_smooths_single_dip():
    d = AdaptiveBpmController().decide(80, 40, [95, 95, 95, 95])
    assert not d.changed  # one bad beat does not whipsaw tempo


def test_controller_bounds():
    c = AdaptiveBpmController(min_bpm=40, max_bpm=120)
    assert c.decide(40, 10, [10, 10]).bpm == 40
    assert c.decide(120, 99, [99, 99]).bpm <= 120


def test_trend_slope():
    assert trend_slope([1, 2, 3, 4]) > 0.99
    assert trend_slope([5]) == 0.0


def _sessions(accs, days):
    now = datetime.utcnow()
    return [NS(completed=True, start_time=now - timedelta(days=d), session_type="gait", accuracy_score=a,
               final_bpm=90, initial_bpm=88, target_bpm=100, duration_seconds=600) for a, d in zip(accs, days)]


PROFILE = NS(condition="parkinsons", baseline_cadence=100, target_cadence=110)


def test_snapshot_is_deidentified():
    snap = build_snapshot(PROFILE, _sessions([70, 72, 75], [6, 3, 1]))
    assert set(snap) == {"condition", "baseline_cadence", "target_cadence", "sessions"}
    assert "notes" not in snap["sessions"][0]


def test_rules_flag_decline_and_inactivity():
    snap = build_snapshot(PROFILE, _sessions([90, 80, 70, 60], [40, 35, 30, 25]))
    r = rule_insights(snap)
    assert "declining_accuracy" in r["flags"] and "inactive" in r["flags"]


def test_rules_need_enough_data():
    r = rule_insights(build_snapshot(PROFILE, _sessions([80], [1])))
    assert not r["flags"] and "Only 1" in r["observations"][0]


def test_agent_without_llm_uses_rules():
    out = InsightsAgent(llm_config=None).summarize(build_snapshot(PROFILE, _sessions([80, 82, 85], [5, 3, 1])))
    assert out["mode"] == "rules" and out["disclaimer"]


def test_agent_tool_loop_and_flags_come_from_rules():
    snap = build_snapshot(PROFILE, _sessions([90, 80, 70, 60], [8, 6, 4, 2]))
    calls = []

    def fake_chat(cfg, messages, tools):
        calls.append(len(messages))
        if len(calls) == 1:
            return {"content": "", "tool_calls": [{"id": "1", "function": {"name": "get_trend", "arguments": "{}"}}]}
        assert any(m["role"] == "tool" for m in messages)
        return {"content": "Accuracy is falling; review tempo."}

    out = InsightsAgent(LLMConfig("http://x", "m"), chat_fn=fake_chat).summarize(snap)
    assert out["mode"] == "llm:m" and out["summary"].startswith("Accuracy is falling")
    assert "declining_accuracy" in out["flags"]  # the LLM cannot remove a rule-based flag


def test_agent_llm_failure_falls_back():
    def boom(*a):
        raise RuntimeError("down")
    snap = build_snapshot(PROFILE, _sessions([80, 82, 85], [5, 3, 1]))
    out = InsightsAgent(LLMConfig("http://x", "m"), chat_fn=boom).summarize(snap)
    assert out["mode"] == "rules" and out["llm_error"] == "RuntimeError"
