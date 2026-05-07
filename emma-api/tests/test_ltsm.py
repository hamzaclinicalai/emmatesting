"""Unit tests for LTSM pipeline modules."""

import sys
import os

# Ensure the emma-api root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pipeline.ltsm.tokens import TokenTracker
from pipeline.ltsm.windows import (
    LTSMWindow, calculate_windows, calculate_all_tier_windows,
    find_results_in_window, format_time, merge_unique_strings,
    ActiveResult, DeepResult, ShortResult, LongResult, BillingCode,
)


# ============================================================================
# TokenTracker tests
# ============================================================================

class TestTokenTracker:
    def test_initial_state(self):
        tt = TokenTracker()
        assert tt.input_tokens == 0
        assert tt.output_tokens == 0
        assert tt.thinking_tokens == 0
        assert tt.call_count == 0

    def test_add_basic(self):
        tt = TokenTracker()
        tt.add(1000, 500, "gemini-2.5-flash")
        assert tt.input_tokens == 1000
        assert tt.output_tokens == 500
        assert tt.call_count == 1

    def test_add_with_tier(self):
        tt = TokenTracker()
        tt.add(1000, 500, "gemini-2.5-flash", tier="active")
        tt.add(2000, 1000, "gemini-2.5-pro", tier="deep")
        assert tt.call_count == 2
        assert "active" in tt.tier_usage
        assert "deep" in tt.tier_usage
        assert tt.tier_usage["active"]["input"] == 1000
        assert tt.tier_usage["deep"]["input"] == 2000

    def test_add_with_thinking_tokens(self):
        tt = TokenTracker()
        tt.add(1000, 800, "gemini-2.5-pro", thinking_tokens=300)
        assert tt.thinking_tokens == 300
        assert tt.output_tokens == 800

    def test_accumulation(self):
        tt = TokenTracker()
        tt.add(100, 50, "gemini-2.5-flash", tier="active")
        tt.add(200, 100, "gemini-2.5-flash", tier="active")
        assert tt.input_tokens == 300
        assert tt.output_tokens == 150
        assert tt.call_count == 2
        assert tt.model_usage["gemini-2.5-flash"]["calls"] == 2

    def test_get_cost(self):
        tt = TokenTracker()
        # 1M input tokens of flash = $0.30, 1M output = $2.50
        tt.add(1_000_000, 1_000_000, "gemini-2.5-flash")
        cost = tt.get_cost()
        assert abs(cost - 2.80) < 0.001

    def test_get_cost_pro(self):
        tt = TokenTracker()
        # 1M input tokens of pro = $1.25, 1M output = $10.00
        tt.add(1_000_000, 1_000_000, "gemini-2.5-pro")
        cost = tt.get_cost()
        assert abs(cost - 11.25) < 0.001

    def test_get_tier_costs(self):
        tt = TokenTracker()
        tt.add(1_000_000, 500_000, "gemini-2.5-flash", tier="active")
        tt.add(500_000, 200_000, "gemini-2.5-pro", tier="deep")
        tier_costs = tt.get_tier_costs()
        assert "active" in tier_costs
        assert "deep" in tier_costs
        assert tier_costs["active"] > 0
        assert tier_costs["deep"] > 0

    def test_get_totals(self):
        tt = TokenTracker()
        tt.add(1000, 500, "gemini-2.5-flash", thinking_tokens=100, tier="active")
        totals = tt.get_totals()
        assert totals["input_tokens"] == 1000
        assert totals["output_tokens"] == 500
        assert totals["thinking_tokens"] == 100
        assert totals["response_tokens"] == 400
        assert totals["call_count"] == 1
        assert "model_breakdown" in totals
        assert "tier_breakdown" in totals
        assert "tier_costs" in totals

    def test_reset(self):
        tt = TokenTracker()
        tt.add(1000, 500, "gemini-2.5-flash", tier="active")
        tt.reset()
        assert tt.input_tokens == 0
        assert tt.output_tokens == 0
        assert tt.call_count == 0
        assert tt.model_usage == {}
        assert tt.tier_usage == {}


# ============================================================================
# Window calculation tests
# ============================================================================

class TestWindows:
    def test_format_time_zero(self):
        assert format_time(0) == "00:00:00"

    def test_format_time_seconds(self):
        assert format_time(45) == "00:00:45"

    def test_format_time_minutes(self):
        assert format_time(125) == "00:02:05"

    def test_format_time_hours(self):
        assert format_time(3661) == "01:01:01"

    def test_calculate_windows_exact_division(self):
        windows = calculate_windows(60.0, 15)
        assert len(windows) == 4
        assert windows[0].start_offset == 0.0
        assert windows[0].end_offset == 15.0
        assert windows[3].start_offset == 45.0
        assert windows[3].end_offset == 60.0

    def test_calculate_windows_partial_final(self):
        windows = calculate_windows(70.0, 15)
        assert len(windows) == 5
        assert windows[4].start_offset == 60.0
        assert windows[4].end_offset == 70.0

    def test_calculate_windows_short_video(self):
        windows = calculate_windows(5.0, 15)
        assert len(windows) == 1
        assert windows[0].start_offset == 0.0
        assert windows[0].end_offset == 5.0

    def test_calculate_windows_indices(self):
        windows = calculate_windows(60.0, 15)
        for i, w in enumerate(windows):
            assert w.index == i

    def test_calculate_all_tier_windows(self):
        all_windows = calculate_all_tier_windows(300.0)  # 5 minutes
        assert "active" in all_windows
        assert "deep" in all_windows
        assert "short" in all_windows
        assert "long" in all_windows
        # 300s / 15s = 20 active windows
        assert len(all_windows["active"]) == 20
        # 300s / 60s = 5 deep windows
        assert len(all_windows["deep"]) == 5
        # 300s / 300s = 1 short window
        assert len(all_windows["short"]) == 1
        # 300s / 900s = 1 long window (partial)
        assert len(all_windows["long"]) == 1

    def test_find_results_in_window(self):
        results = [
            ActiveResult(window=LTSMWindow(0, 15, 0), segment_analysis="a"),
            ActiveResult(window=LTSMWindow(15, 30, 1), segment_analysis="b"),
            ActiveResult(window=LTSMWindow(30, 45, 2), segment_analysis="c"),
            ActiveResult(window=LTSMWindow(45, 60, 3), segment_analysis="d"),
        ]
        found = find_results_in_window(results, 0.0, 30.0)
        assert len(found) == 2
        assert found[0].segment_analysis == "a"
        assert found[1].segment_analysis == "b"

    def test_find_results_empty(self):
        found = find_results_in_window([], 0.0, 60.0)
        assert len(found) == 0


# ============================================================================
# Utility function tests
# ============================================================================

class TestMergeUniqueStrings:
    def test_basic_merge(self):
        result = merge_unique_strings(["a", "b"], ["c", "d"])
        assert result == ["a", "b", "c", "d"]

    def test_deduplication(self):
        result = merge_unique_strings(["a", "b"], ["b", "c"])
        assert result == ["a", "b", "c"]

    def test_strips_whitespace(self):
        result = merge_unique_strings(["  a  ", "b"], ["a", "c"])
        assert result == ["a", "b", "c"]

    def test_filters_empty(self):
        result = merge_unique_strings(["a", "", "b"], ["", "c"])
        assert result == ["a", "b", "c"]

    def test_preserves_order(self):
        result = merge_unique_strings(["z", "a"], ["m", "a"])
        assert result == ["z", "a", "m"]


# ============================================================================
# JSON parsing tests (via GeminiClient.safe_parse_json)
# ============================================================================

class TestSafeParseJson:
    """Test safe_parse_json without requiring Vertex AI credentials."""

    def _parse(self, text, fallback=None):
        """Standalone safe_parse_json for testing without GeminiClient."""
        import json
        import re

        if fallback is None:
            fallback = {}
        if not text:
            return fallback

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            json_str = text.strip()
            if "```" in json_str:
                match = re.search(r"```(?:json)?\s*([\s\S]*?)```", json_str)
                if match:
                    json_str = match.group(1).strip()

            first_brace = json_str.find("{")
            last_brace = json_str.rfind("}")

            if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
                json_str = json_str[first_brace:last_brace + 1]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    repaired = json_str
                    open_braces = repaired.count("{")
                    close_braces = repaired.count("}")
                    open_brackets = repaired.count("[")
                    close_brackets = repaired.count("]")
                    repaired += "]" * (open_brackets - close_brackets)
                    repaired += "}" * (open_braces - close_braces)
                    try:
                        return json.loads(repaired)
                    except json.JSONDecodeError:
                        return fallback

            return fallback

    def test_valid_json(self):
        result = self._parse('{"key": "value"}')
        assert result == {"key": "value"}

    def test_empty_input(self):
        result = self._parse("")
        assert result == {}

    def test_none_input(self):
        result = self._parse(None)
        assert result == {}

    def test_markdown_code_block(self):
        text = '```json\n{"key": "value"}\n```'
        result = self._parse(text)
        assert result == {"key": "value"}

    def test_surrounding_text(self):
        text = 'Here is the analysis:\n{"key": "value"}\nEnd of response.'
        result = self._parse(text)
        assert result == {"key": "value"}

    def test_truncated_json_repair_missing_outer_brace(self):
        # Repair adds missing closing braces/brackets at the end
        text = '{"key": "value", "nested": {"inner": true}'
        result = self._parse(text)
        assert result["key"] == "value"
        assert result["nested"]["inner"] is True

    def test_truncated_json_no_close_falls_back(self):
        # Without any closing brace, repair can't find boundaries
        text = '{"items": ["a", "b", "c"'
        result = self._parse(text, {"fallback": True})
        assert result == {"fallback": True}

    def test_fallback_on_garbage(self):
        result = self._parse("not json at all", {"default": True})
        assert result == {"default": True}

    def test_nested_json(self):
        text = '{"outer": {"inner": [1, 2, 3]}}'
        result = self._parse(text)
        assert result["outer"]["inner"] == [1, 2, 3]


# ============================================================================
# Data class tests
# ============================================================================

class TestDataClasses:
    def test_active_result_defaults(self):
        window = LTSMWindow(0, 15, 0)
        r = ActiveResult(window=window)
        assert r.segment_analysis == ""
        assert r.instruments_detected == []
        assert r.safety_flags == []
        assert r.raw_json is None

    def test_deep_result_defaults(self):
        window = LTSMWindow(0, 60, 0)
        r = DeepResult(window=window)
        assert r.brief_event == "Procedure continues"
        assert r.active_context == []

    def test_long_result_billing_codes(self):
        window = LTSMWindow(0, 900, 0)
        r = LongResult(
            window=window,
            icd_codes=[BillingCode("M23.21", "Medial meniscus tear")],
            cpt_codes=[BillingCode("29881", "Arthroscopic meniscectomy")],
        )
        assert len(r.icd_codes) == 1
        assert r.icd_codes[0].code == "M23.21"
        assert r.cpt_codes[0].justification == "Arthroscopic meniscectomy"
