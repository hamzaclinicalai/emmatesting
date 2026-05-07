"""Per-window tier processing for LTSM analysis.

Each method processes a single time window at a specific tier level.
"""

import asyncio
from typing import Optional

from google.genai import types

from config import GEMINI_MODELS, MODEL_CONFIG
from pipeline.ltsm.client import GeminiClient
from pipeline.ltsm.windows import (
    LTSMWindow, ActiveResult, DeepResult, ShortResult, LongResult,
    BillingCode, format_time, merge_unique_strings,
)


class TierProcessor:
    """Processes individual windows at each tier level."""

    def __init__(self, client: GeminiClient, procedure_config, active_model_override: Optional[str] = None):
        self.client = client
        self.procedure_config = procedure_config
        self.active_model = active_model_override or GEMINI_MODELS["ACTIVE_THINKING"]

    async def process_active(
        self,
        file_uri: str,
        mime_type: str,
        window: LTSMWindow,
        context_string: str = ""
    ) -> ActiveResult:
        """Process a single Active window (15s) with optional context injection."""
        start_time = format_time(window.start_offset)
        end_time = format_time(window.end_offset)

        async def operation():
            response = await asyncio.to_thread(
                self.client.client.models.generate_content,
                model=self.active_model,
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(
                                file_data=types.FileData(
                                    file_uri=file_uri,
                                    mime_type=mime_type
                                ),
                                video_metadata=types.VideoMetadata(
                                    start_offset=f"{window.start_offset}s",
                                    end_offset=f"{window.end_offset}s"
                                )
                            ),
                            types.Part(text=context_string + self.procedure_config.ACTIVE_THINKING_PROMPT),
                            types.Part(text=self.procedure_config.ACTIVE_THINKING_JSON_SCHEMA),
                        ]
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=MODEL_CONFIG["active"]["temperature"],
                    top_p=MODEL_CONFIG["active"]["top_p"],
                    max_output_tokens=MODEL_CONFIG["active"]["max_output_tokens"],
                    response_mime_type="application/json",
                )
            )
            return response

        response = await self.client.with_retry(operation, f"Active {start_time}-{end_time}")
        self.client.track_usage(response, self.active_model, tier="active")

        result = self.client.safe_parse_json(response.text)

        return ActiveResult(
            window=window,
            segment_analysis=result.get("segment_analysis", ""),
            primary_activity=result.get("primary_activity", ""),
            anatomical_location=result.get("anatomical_location", ""),
            instruments_detected=result.get("instruments_detected", []),
            safety_flags=result.get("safety_flags", []),
            raw_json=result,
        )

    async def process_deep(
        self,
        file_uri: str,
        mime_type: str,
        window: LTSMWindow,
        active_context: list[ActiveResult],
        memory_context: str = ""
    ) -> DeepResult:
        """Process a single Deep window (60s)."""
        start_time = format_time(window.start_offset)
        end_time = format_time(window.end_offset)

        active_context_text = ""
        if active_context:
            context_summaries = "\n".join([
                f"[Active {i + 1} ({format_time(a.window.start_offset)}-{format_time(a.window.end_offset)})]: {a.segment_analysis}"
                for i, a in enumerate(active_context)
            ])
            active_context_text = f"\n\nContext from Active Thinking analyses in this window:\n{context_summaries}\n\n"

        full_context = memory_context + active_context_text

        async def operation():
            response = await asyncio.to_thread(
                self.client.client.models.generate_content,
                model=GEMINI_MODELS["DEEP_THOUGHT"],
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(
                                file_data=types.FileData(
                                    file_uri=file_uri,
                                    mime_type=mime_type
                                ),
                                video_metadata=types.VideoMetadata(
                                    start_offset=f"{window.start_offset}s",
                                    end_offset=f"{window.end_offset}s"
                                )
                            ),
                            types.Part(text=full_context + self.procedure_config.DEEP_THOUGHT_PROMPT),
                            types.Part(text=self.procedure_config.DEEP_THOUGHT_JSON_SCHEMA),
                        ]
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=MODEL_CONFIG["deep"]["temperature"],
                    top_p=MODEL_CONFIG["deep"]["top_p"],
                    max_output_tokens=MODEL_CONFIG["deep"]["max_output_tokens"],
                    response_mime_type="application/json",
                )
            )
            return response

        response = await self.client.with_retry(operation, f"Deep {start_time}-{end_time}")
        self.client.track_usage(response, GEMINI_MODELS["DEEP_THOUGHT"], tier="deep")

        result = self.client.safe_parse_json(response.text)

        return DeepResult(
            window=window,
            segment_analysis=result.get("segment_analysis", ""),
            primary_activity=result.get("primary_activity", ""),
            anatomical_location=result.get("anatomical_location", ""),
            instruments_detected=result.get("instruments_detected", []),
            safety_flags=result.get("safety_flags", []),
            brief_event=result.get("brief_event", "Procedure continues"),
            active_context=active_context,
            raw_json=result,
        )

    async def process_short(
        self,
        window: LTSMWindow,
        deep_context: list[DeepResult]
    ) -> ShortResult:
        """Process a single Short-Term window (5min, text-only)."""
        start_time = format_time(window.start_offset)
        end_time = format_time(window.end_offset)

        if not deep_context:
            return ShortResult(
                window=window,
                segment_analysis="No deep results in this window",
                deep_results_count=0,
            )

        deep_summaries = "\n\n".join([
            f"[Deep Thought {i + 1} ({format_time(d.window.start_offset)}-{format_time(d.window.end_offset)})]:\n"
            f"Analysis: {d.segment_analysis}\n"
            f"Activity: {d.primary_activity}\n"
            f"Location: {d.anatomical_location}\n"
            f"Instruments: {', '.join(d.instruments_detected) or 'None'}\n"
            f"Safety: {', '.join(d.safety_flags) or 'None'}"
            for i, d in enumerate(deep_context)
        ])

        context_text = f"Deep Thought analyses for this 5-minute window ({start_time}-{end_time}):\n\n{deep_summaries}\n\n"

        async def operation():
            response = await asyncio.to_thread(
                self.client.client.models.generate_content,
                model=GEMINI_MODELS["SHORT_TERM"],
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(text=context_text + self.procedure_config.SHORT_TERM_PROMPT),
                            types.Part(text=self.procedure_config.SHORT_TERM_JSON_SCHEMA),
                        ]
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=MODEL_CONFIG["short"]["temperature"],
                    top_p=MODEL_CONFIG["short"]["top_p"],
                    max_output_tokens=MODEL_CONFIG["short"]["max_output_tokens"],
                    response_mime_type="application/json",
                )
            )
            return response

        response = await self.client.with_retry(operation, f"Short {start_time}-{end_time}")
        self.client.track_usage(response, GEMINI_MODELS["SHORT_TERM"], tier="short")

        result = self.client.safe_parse_json(response.text)

        all_instruments = merge_unique_strings(
            result.get("instruments_detected", []),
            *[d.instruments_detected for d in deep_context]
        )
        all_flags = merge_unique_strings(
            result.get("safety_flags", []),
            *[d.safety_flags for d in deep_context]
        )

        return ShortResult(
            window=window,
            segment_analysis=result.get("segment_analysis", ""),
            primary_activity=result.get("primary_activity", ""),
            anatomical_location=result.get("anatomical_location", ""),
            instruments_detected=all_instruments,
            safety_flags=all_flags,
            deep_results_count=len(deep_context),
            raw_json=result,
        )

    async def process_long(
        self,
        window: LTSMWindow,
        deep_context: list[DeepResult],
        short_context: list[ShortResult],
        prior_long_results: list[LongResult]
    ) -> LongResult:
        """Process a single Long-Term window (15min, text-only)."""
        start_time = format_time(window.start_offset)
        end_time = format_time(window.end_offset)

        if not deep_context and not short_context:
            return LongResult(
                window=window,
                segment_analysis="No results in this window",
                deep_results_count=0,
                short_results_count=0,
            )

        context_parts = []

        if prior_long_results:
            prior_summaries = "\n".join([
                f"[Prior {i + 1} ({format_time(l.window.start_offset)}-{format_time(l.window.end_offset)})]: {l.segment_analysis[:500]}"
                for i, l in enumerate(prior_long_results)
            ])
            context_parts.append(f"PRIOR LONG-TERM SUMMARIES:\n{prior_summaries}")

        if short_context:
            short_summaries = "\n\n".join([
                f"[Short {i + 1} ({format_time(s.window.start_offset)}-{format_time(s.window.end_offset)})]:\n"
                f"Analysis: {s.segment_analysis}\n"
                f"Activity: {s.primary_activity}\n"
                f"Instruments: {', '.join(s.instruments_detected[:10]) or 'None'}"
                for i, s in enumerate(short_context)
            ])
            context_parts.append(f"SHORT-TERM SUMMARIES (5-min windows):\n{short_summaries}")

        if deep_context:
            brief_events = [
                f"{format_time(d.window.end_offset)}: {d.brief_event}"
                for d in deep_context
                if d.brief_event and d.brief_event != "Procedure continues"
            ]
            if brief_events:
                context_parts.append(f"KEY EVENTS:\n" + "\n".join(brief_events))

        context_text = "\n\n---\n\n".join(context_parts) + "\n\n"

        segment_duration = window.end_offset - window.start_offset
        long_prompt = self.procedure_config.LONG_TERM_PROMPT.format(
            segment_start=start_time,
            segment_end=end_time,
            segment_duration_seconds=segment_duration
        )

        async def operation():
            response = await asyncio.to_thread(
                self.client.client.models.generate_content,
                model=GEMINI_MODELS["LONG_TERM"],
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(text=context_text + long_prompt),
                            types.Part(text=self.procedure_config.LONG_TERM_JSON_SCHEMA),
                        ]
                    )
                ],
                config=types.GenerateContentConfig(
                    temperature=MODEL_CONFIG["long"]["temperature"],
                    top_p=MODEL_CONFIG["long"]["top_p"],
                    max_output_tokens=MODEL_CONFIG["long"]["max_output_tokens"],
                    response_mime_type="application/json",
                )
            )
            return response

        response = await self.client.with_retry(operation, f"Long {start_time}-{end_time}")
        self.client.track_usage(response, GEMINI_MODELS["LONG_TERM"], tier="long")

        result = self.client.safe_parse_json(response.text)

        all_instruments = merge_unique_strings(
            result.get("instruments_detected", []),
            *[d.instruments_detected for d in deep_context],
            *[s.instruments_detected for s in short_context]
        )
        all_flags = merge_unique_strings(
            result.get("safety_flags", []),
            *[d.safety_flags for d in deep_context],
            *[s.safety_flags for s in short_context]
        )

        icd_codes = [
            BillingCode(code=c.get("code", ""), justification=c.get("justification", ""))
            for c in result.get("icd_codes", [])
        ]
        cpt_codes = [
            BillingCode(code=c.get("code", ""), justification=c.get("justification", ""))
            for c in result.get("cpt_codes", [])
        ]

        return LongResult(
            window=window,
            segment_analysis=result.get("segment_analysis", ""),
            primary_activity=result.get("primary_activity", ""),
            anatomical_location=result.get("anatomical_location", ""),
            instruments_detected=all_instruments,
            safety_flags=all_flags,
            icd_codes=icd_codes,
            cpt_codes=cpt_codes,
            deep_results_count=len(deep_context),
            short_results_count=len(short_context),
            raw_json=result,
        )
