"""Token usage tracking and cost accounting for LTSM analysis."""

from config import MODEL_PRICING, GEMINI_MODELS


class TokenTracker:
    """Tracks token usage and calculates costs with per-tier and thinking token breakdown."""

    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self.thinking_tokens = 0
        self.model_usage: dict[str, dict[str, int]] = {}
        self.tier_usage: dict[str, dict[str, int]] = {}
        self.call_count = 0

    def add(self, input_tokens: int, output_tokens: int, model: str,
            thinking_tokens: int = 0, tier: str = ""):
        """Add token usage for a model, optionally tagged by tier."""
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.thinking_tokens += thinking_tokens
        self.call_count += 1

        if model not in self.model_usage:
            self.model_usage[model] = {"input": 0, "output": 0, "thinking": 0, "calls": 0}
        self.model_usage[model]["input"] += input_tokens
        self.model_usage[model]["output"] += output_tokens
        self.model_usage[model]["thinking"] += thinking_tokens
        self.model_usage[model]["calls"] += 1

        if tier:
            if tier not in self.tier_usage:
                self.tier_usage[tier] = {"input": 0, "output": 0, "thinking": 0, "calls": 0}
            self.tier_usage[tier]["input"] += input_tokens
            self.tier_usage[tier]["output"] += output_tokens
            self.tier_usage[tier]["thinking"] += thinking_tokens
            self.tier_usage[tier]["calls"] += 1

    def get_cost(self) -> float:
        """Calculate total cost based on model pricing."""
        total = 0.0
        for model, usage in self.model_usage.items():
            pricing = MODEL_PRICING.get(model, MODEL_PRICING["gemini-2.5-pro"])
            total += (usage["input"] / 1_000_000) * pricing["input"]
            total += (usage["output"] / 1_000_000) * pricing["output"]
        return total

    def get_tier_costs(self) -> dict[str, float]:
        """Calculate cost per tier."""
        tier_models = {
            "active": GEMINI_MODELS["ACTIVE_THINKING"],
            "deep": GEMINI_MODELS["DEEP_THOUGHT"],
            "short": GEMINI_MODELS["SHORT_TERM"],
            "long": GEMINI_MODELS["LONG_TERM"],
            "synthesis": GEMINI_MODELS["LONG_TERM"],
            "consolidation": GEMINI_MODELS["CONSOLIDATION"],
            "verification": GEMINI_MODELS["VERIFICATION"],
            "narrative": GEMINI_MODELS["NARRATIVE"],
        }
        costs = {}
        for tier, usage in self.tier_usage.items():
            model = tier_models.get(tier, "gemini-2.5-pro")
            pricing = MODEL_PRICING.get(model, MODEL_PRICING["gemini-2.5-pro"])
            cost = (usage["input"] / 1_000_000) * pricing["input"]
            cost += (usage["output"] / 1_000_000) * pricing["output"]
            costs[tier] = round(cost, 6)
        return costs

    def get_totals(self) -> dict:
        """Get total usage summary with per-tier breakdown."""
        tier_costs = self.get_tier_costs()
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "thinking_tokens": self.thinking_tokens,
            "response_tokens": self.output_tokens - self.thinking_tokens,
            "total_cost": round(self.get_cost(), 6),
            "call_count": self.call_count,
            "model_breakdown": self.model_usage,
            "tier_breakdown": self.tier_usage,
            "tier_costs": tier_costs,
        }

    def reset(self):
        """Reset all counters."""
        self.input_tokens = 0
        self.output_tokens = 0
        self.thinking_tokens = 0
        self.model_usage = {}
        self.tier_usage = {}
        self.call_count = 0
