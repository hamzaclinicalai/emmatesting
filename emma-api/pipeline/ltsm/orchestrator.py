"""Pipelined LTSM execution engine.

Manages the full analysis lifecycle: video preparation, tiered processing with
hierarchical memory feedback, and post-tier synthesis.
"""

import asyncio
import logging
from datetime import datetime
from typing import Callable, Optional

from config import TIMING
from pipeline.ltsm.client import GeminiClient
from pipeline.ltsm.tokens import TokenTracker
from pipeline.ltsm.windows import (
    ActiveResult, DeepResult, ShortResult, LongResult,
    calculate_all_tier_windows, find_results_in_window, format_time,
)
from pipeline.ltsm.tiers import TierProcessor
from pipeline.ltsm.synthesis import Synthesizer

logger = logging.getLogger(__name__)


class LTSMOrchestrator:
    """Pipelined execution engine for LTSM tiered video analysis."""

    def __init__(
        self,
        client: GeminiClient,
        procedure_type: str,
        active_model_override: Optional[str] = None,
    ):
        from procedures import get_procedure_config
        self.client = client
        self.procedure_config = get_procedure_config(procedure_type)
        self.procedure_type = procedure_type
        self.tier_processor = TierProcessor(client, self.procedure_config, active_model_override)
        self.synthesizer = Synthesizer(client, self.procedure_config)

    def build_hierarchical_memory_context(
        self,
        latest_long: Optional[LongResult],
        latest_short: Optional[ShortResult],
        recent_deeps: list[DeepResult],
        for_tier: str = "active"
    ) -> str:
        """Build hierarchical memory context string for lower tiers."""
        sections = []

        if latest_long:
            long_section = f"""═══ LONG-TERM MEMORY (15-minute synthesis) ═══
This represents your accumulated understanding of the procedure so far.
Use this as background context - it captures the broader narrative.

Time Range: {format_time(latest_long.window.start_offset)} - {format_time(latest_long.window.end_offset)}
Procedure Progress: {latest_long.segment_analysis[:500] if latest_long.segment_analysis else 'N/A'}
Current Phase: {latest_long.primary_activity or 'N/A'}
Anatomical Focus: {latest_long.anatomical_location or 'N/A'}
Key Instruments: {', '.join(latest_long.instruments_detected[:5]) if latest_long.instruments_detected else 'None noted'}"""
            if latest_long.safety_flags:
                long_section += f"\n⚠️ Active Concerns: {', '.join(latest_long.safety_flags)}"
            sections.append(long_section)

        if latest_short:
            short_section = f"""═══ SHORT-TERM MEMORY (5-minute aggregation) ═══
This is your recent working memory - what happened in the last few minutes.
Reference this for immediate procedural context and continuity.

Time Range: {format_time(latest_short.window.start_offset)} - {format_time(latest_short.window.end_offset)}
Recent Activity: {latest_short.segment_analysis[:400] if latest_short.segment_analysis else 'N/A'}
Current Action: {latest_short.primary_activity or 'N/A'}
Location: {latest_short.anatomical_location or 'N/A'}
Active Instruments: {', '.join(latest_short.instruments_detected[:5]) if latest_short.instruments_detected else 'None noted'}"""
            if latest_short.safety_flags:
                short_section += f"\n⚠️ Recent Flags: {', '.join(latest_short.safety_flags)}"
            sections.append(short_section)

        if for_tier == "active" and recent_deeps:
            deep_summaries = []
            for d in recent_deeps[-2:]:
                deep_summaries.append(
                    f"  [{format_time(d.window.start_offset)}-{format_time(d.window.end_offset)}]: "
                    f"{d.brief_event or d.primary_activity or 'Procedure continues'}"
                )
            deep_section = f"""═══ DEEP THOUGHT MEMORY (60-second observations) ═══
These are your most recent detailed observations. They inform what just happened.

Recent Events:
{chr(10).join(deep_summaries)}"""
            sections.append(deep_section)

        if not sections:
            return ""

        header = """╔══════════════════════════════════════════════════════════════╗
║  HIERARCHICAL MEMORY CONTEXT                                   ║
║  This context represents your accumulated understanding.       ║
║  Higher tiers = broader perspective, lower tiers = more detail ║
╚══════════════════════════════════════════════════════════════╝

"""
        footer = """
═══════════════════════════════════════════════════════════════
Now analyze the CURRENT video segment with this context in mind.
Your analysis should build upon and be consistent with this memory.
═══════════════════════════════════════════════════════════════

"""
        return header + "\n\n".join(sections) + footer

    @staticmethod
    def result_to_dict(r) -> dict:
        """Convert a tier result dataclass to a serializable dict."""
        d = {
            "window": {
                "start_offset": r.window.start_offset,
                "end_offset": r.window.end_offset,
                "index": r.window.index,
            },
            "segment_analysis": r.segment_analysis,
            "primary_activity": r.primary_activity,
            "anatomical_location": r.anatomical_location,
            "instruments_detected": r.instruments_detected,
            "safety_flags": r.safety_flags,
        }
        if hasattr(r, "brief_event"):
            d["brief_event"] = r.brief_event
        if hasattr(r, "icd_codes"):
            d["icd_codes"] = [{"code": c.code, "justification": c.justification} for c in r.icd_codes]
        if hasattr(r, "cpt_codes"):
            d["cpt_codes"] = [{"code": c.code, "justification": c.justification} for c in r.cpt_codes]
        if hasattr(r, "deep_results_count"):
            d["deep_results_count"] = r.deep_results_count
        if hasattr(r, "short_results_count"):
            d["short_results_count"] = r.short_results_count
        return d

    async def analyze(
        self,
        video_path: str,
        gcs_uri: Optional[str] = None,
        duration_override: Optional[float] = None,
        progress_callback: Optional[Callable[[str, int, int, str], None]] = None,
        result_callback: Optional[Callable[[str, int, dict], None]] = None,
    ) -> dict:
        """Run the full pipelined LTSM analysis.

        Returns complete analysis dict with tier results, final analysis,
        token usage, and metadata.
        """
        self.client.log(f"Starting OPTIMIZED PIPELINED LTSM processing for: {video_path or gcs_uri}")
        self.client.token_tracker.reset()

        # Use higher concurrency for pipelined mode
        original_max_concurrent = self.client.max_concurrent
        self.client.max_concurrent = TIMING["MAX_CONCURRENT_REQUESTS_VERTEX_PIPELINED"]
        self.client.log(f"Using pipelined concurrency: {self.client.max_concurrent}")

        # Prepare video source
        if progress_callback and gcs_uri:
            progress_callback("prepare", 0, 1, "Preparing video source...")

        source = await self.client.prepare_video_source(video_path, gcs_uri, duration_override, progress_callback=progress_callback)
        video_duration = source.duration_seconds

        if progress_callback:
            progress_callback("upload", 1, 1, f"Video ready — {int(video_duration // 60)}:{int(video_duration % 60):02d}")

        self.client.log(f"Video duration: {video_duration}s, URI: {source.uri}")

        try:
            # Calculate all windows upfront
            windows = calculate_all_tier_windows(video_duration)
            self.client.log(f"Windows: Active={len(windows['active'])}, Deep={len(windows['deep'])}, Short={len(windows['short'])}, Long={len(windows['long'])}")

            # Results storage
            active_results: dict[int, ActiveResult] = {}
            deep_results: dict[int, DeepResult] = {}
            short_results: list[ShortResult] = []
            long_results: list[LongResult] = []

            # Latest context from each tier (for feedback)
            latest_long: Optional[LongResult] = None
            latest_short: Optional[ShortResult] = None
            completed_deep_indices: list[int] = []

            # Semaphore for API rate limiting
            semaphore = asyncio.Semaphore(self.client.max_concurrent)

            # Progress tracking
            completed_counts = {"active": 0, "deep": 0, "short": 0, "long": 0}
            total_tasks = len(windows["active"]) + len(windows["deep"]) + len(windows["short"]) + len(windows["long"])

            def update_progress(phase: str = ""):
                if progress_callback:
                    total_done = sum(completed_counts.values())
                    progress_callback(phase or "processing", total_done, total_tasks,
                        f"A:{completed_counts['active']}/{len(windows['active'])} "
                        f"D:{completed_counts['deep']}/{len(windows['deep'])} "
                        f"S:{completed_counts['short']}/{len(windows['short'])} "
                        f"L:{completed_counts['long']}/{len(windows['long'])}")

            # Batch config
            active_batch_size = TIMING["DEEP_TRIGGER_ACTIVE_COUNT"]
            active_windows = windows["active"]
            deep_windows = windows["deep"]
            short_windows = windows["short"]
            long_windows = windows["long"]

            def get_recent_deeps(max_count: int = 3) -> list[DeepResult]:
                recent_indices = completed_deep_indices[-max_count:] if completed_deep_indices else []
                return [deep_results[i] for i in recent_indices if i in deep_results]

            # Process a single Active window with current best context
            async def process_active(idx: int, context_snapshot: str):
                async with semaphore:
                    window = active_windows[idx]
                    try:
                        result = await self.tier_processor.process_active(
                            source.uri, source.mime_type, window, context_snapshot
                        )
                    except Exception as e:
                        logger.error(f"Active {idx} failed: {e}", exc_info=True)
                        result = ActiveResult(window=window, segment_analysis="Error")
                    active_results[idx] = result
                    completed_counts["active"] += 1
                    if result_callback:
                        result_callback("active", idx, self.result_to_dict(result))
                    return result

            # Process a single Deep window
            async def process_deep(idx: int, memory_context: str):
                async with semaphore:
                    window = deep_windows[idx]
                    active_context = [
                        active_results[i] for i in range(len(active_windows))
                        if i in active_results and
                        active_windows[i].start_offset >= window.start_offset and
                        active_windows[i].end_offset <= window.end_offset
                    ]
                    try:
                        result = await self.tier_processor.process_deep(
                            source.uri, source.mime_type, window, active_context,
                            memory_context=memory_context
                        )
                    except Exception as e:
                        logger.error(f"Deep {idx} failed: {e}", exc_info=True)
                        result = DeepResult(window=window, segment_analysis="Error", brief_event="Error")
                    deep_results[idx] = result
                    completed_deep_indices.append(idx)
                    completed_counts["deep"] += 1
                    if result_callback:
                        result_callback("deep", idx, self.result_to_dict(result))
                    return result

            self.client.log("Starting optimized pipeline with overlapped Active/Deep processing")

            # Phase-based processing with Short/Long checkpoints
            num_batches = (len(active_windows) + active_batch_size - 1) // active_batch_size
            pending_deep_task: Optional[asyncio.Task] = None
            deep_idx = 0

            for batch_idx in range(num_batches):
                batch_start = batch_idx * active_batch_size
                batch_end = min(batch_start + active_batch_size, len(active_windows))
                batch_indices = list(range(batch_start, batch_end))

                # Build context snapshot
                context_snapshot = self.build_hierarchical_memory_context(
                    latest_long=latest_long,
                    latest_short=latest_short,
                    recent_deeps=get_recent_deeps(3),
                    for_tier="active"
                )

                # Wait for previous Deep task
                if pending_deep_task is not None:
                    await pending_deep_task
                    pending_deep_task = None
                    update_progress("deep")

                # Launch Active batch
                active_tasks = [
                    asyncio.create_task(process_active(i, context_snapshot))
                    for i in batch_indices
                ]

                # Wait for Active batch
                await asyncio.gather(*active_tasks)
                update_progress("active")

                # Launch Deep for this batch (runs in parallel with next Active batch)
                if deep_idx < len(deep_windows):
                    deep_memory = self.build_hierarchical_memory_context(
                        latest_long=latest_long,
                        latest_short=latest_short,
                        recent_deeps=[],
                        for_tier="deep"
                    )
                    pending_deep_task = asyncio.create_task(process_deep(deep_idx, deep_memory))
                    deep_idx += 1

                    # Short checkpoint
                    if deep_idx % TIMING["SHORT_TRIGGER_DEEP_COUNT"] == 0:
                        if pending_deep_task:
                            await pending_deep_task
                            pending_deep_task = None
                            update_progress("deep")

                        short_idx = deep_idx // TIMING["SHORT_TRIGGER_DEEP_COUNT"] - 1
                        if short_idx < len(short_windows):
                            short_window = short_windows[short_idx]
                            deep_context = find_results_in_window(
                                list(deep_results.values()),
                                short_window.start_offset,
                                short_window.end_offset
                            )
                            try:
                                short_result = await self.tier_processor.process_short(short_window, deep_context)
                            except Exception as e:
                                logger.error(f"Short {short_idx} failed: {e}", exc_info=True)
                                short_result = ShortResult(window=short_window, segment_analysis="Error")

                            short_results.append(short_result)
                            latest_short = short_result
                            completed_counts["short"] += 1
                            if result_callback:
                                result_callback("short", short_idx, self.result_to_dict(short_result))
                            self.client.log(f"Short {short_idx + 1} complete → feeding back to subsequent windows")
                            update_progress("short")

                            # Long checkpoint
                            if len(short_results) % TIMING["LONG_TRIGGER_SHORT_COUNT"] == 0:
                                long_idx = len(short_results) // TIMING["LONG_TRIGGER_SHORT_COUNT"] - 1
                                if long_idx < len(long_windows):
                                    long_window = long_windows[long_idx]
                                    long_deep_ctx = find_results_in_window(
                                        list(deep_results.values()),
                                        long_window.start_offset,
                                        long_window.end_offset
                                    )
                                    long_short_ctx = find_results_in_window(
                                        short_results,
                                        long_window.start_offset,
                                        long_window.end_offset
                                    )
                                    try:
                                        long_result = await self.tier_processor.process_long(
                                            long_window, long_deep_ctx, long_short_ctx, long_results
                                        )
                                    except Exception as e:
                                        logger.error(f"Long {long_idx} failed: {e}", exc_info=True)
                                        long_result = LongResult(window=long_window, segment_analysis="Error")

                                    long_results.append(long_result)
                                    latest_long = long_result
                                    completed_counts["long"] += 1
                                    if result_callback:
                                        result_callback("long", long_idx, self.result_to_dict(long_result))
                                    self.client.log(f"Long {long_idx + 1} complete → feeding back to all tiers")
                                    update_progress("long")

            # Wait for final pending Deep task
            if pending_deep_task:
                await pending_deep_task
                update_progress("deep")

            # Process remaining Deep windows
            while deep_idx < len(deep_windows):
                deep_memory = self.build_hierarchical_memory_context(
                    latest_long=latest_long, latest_short=latest_short, recent_deeps=[], for_tier="deep"
                )
                await process_deep(deep_idx, deep_memory)
                deep_idx += 1
                update_progress("deep")

            # Process remaining Short windows
            while len(short_results) < len(short_windows):
                idx = len(short_results)
                short_window = short_windows[idx]
                deep_context = find_results_in_window(
                    list(deep_results.values()), short_window.start_offset, short_window.end_offset
                )
                try:
                    short_result = await self.tier_processor.process_short(short_window, deep_context)
                except Exception as e:
                    logger.error(f"Short {idx} failed: {e}", exc_info=True)
                    short_result = ShortResult(window=short_window, segment_analysis="Error")
                short_results.append(short_result)
                latest_short = short_result
                completed_counts["short"] += 1
                if result_callback:
                    result_callback("short", idx, self.result_to_dict(short_result))
                update_progress("short")

            # Process remaining Long windows
            while len(long_results) < len(long_windows):
                idx = len(long_results)
                long_window = long_windows[idx]
                long_deep_ctx = find_results_in_window(
                    list(deep_results.values()), long_window.start_offset, long_window.end_offset
                )
                long_short_ctx = find_results_in_window(
                    short_results, long_window.start_offset, long_window.end_offset
                )
                try:
                    long_result = await self.tier_processor.process_long(
                        long_window, long_deep_ctx, long_short_ctx, long_results
                    )
                except Exception as e:
                    logger.error(f"Long {idx} failed: {e}", exc_info=True)
                    long_result = LongResult(window=long_window, segment_analysis="Error")
                long_results.append(long_result)
                latest_long = long_result
                completed_counts["long"] += 1
                if result_callback:
                    result_callback("long", idx, self.result_to_dict(long_result))
                update_progress("long")

            # Convert dicts to sorted lists
            active_list = [active_results[i] for i in sorted(active_results.keys())]
            deep_list = [deep_results[i] for i in sorted(deep_results.keys())]

            self.client.log(f"All tiers complete: Active={len(active_list)}, Deep={len(deep_list)}, Short={len(short_results)}, Long={len(long_results)}")

            # === 3-Phase Post-Tier Pipeline ===
            all_tier_context = self.synthesizer.format_all_tier_results(
                active_list, deep_list, short_results, long_results
            )
            self.client.log(f"Formatted all-tier context: {len(all_tier_context)} chars")

            consolidated = await self.synthesizer.consolidate(
                all_tier_context, video_duration,
                lambda msg: progress_callback("consolidation", 0, 1, msg) if progress_callback else None
            )

            if not consolidated:
                self.client.log("Consolidation failed — returning tier results without final analysis")
                final_analysis = {"procedure_summary": "Consolidation failed. See tier results."}
            else:
                if result_callback:
                    result_callback("consolidation", 0, consolidated)

                verified = await self.synthesizer.verify(
                    source.uri, source.mime_type, consolidated, video_duration,
                    lambda msg: progress_callback("verification", 0, 1, msg) if progress_callback else None
                )
                if not verified:
                    self.client.log("Verification failed — trusting consolidation as-is")
                    verified = consolidated

                if result_callback:
                    result_callback("verification", 0, verified)

                narrative = await self.synthesizer.narrate(
                    verified, video_duration,
                    lambda msg: progress_callback("narrative", 0, 1, msg) if progress_callback else None
                )

                if result_callback:
                    result_callback("narrative", 0, {"procedure_summary": narrative or ""})

                final_analysis = self.synthesizer.build_final_analysis(
                    consolidated, verified, narrative, active_list, deep_list
                )

            if progress_callback:
                progress_callback("combine", 1, 1, "Processing complete")

            return self._build_output(
                video_path or gcs_uri, video_duration,
                active_list, deep_list, short_results, long_results,
                final_analysis
            )

        finally:
            self.client.max_concurrent = original_max_concurrent
            await self.client.cleanup_video_source(source)

    def _build_output(
        self,
        video_path: str,
        duration: float,
        active_results: list[ActiveResult],
        deep_results: list[DeepResult],
        short_results: list[ShortResult],
        long_results: list[LongResult],
        final_analysis: dict
    ) -> dict:
        """Build the final output dictionary."""
        token_usage = self.client.token_tracker.get_totals()

        return {
            "active_results": [self.result_to_dict(r) for r in active_results],
            "deep_results": [self.result_to_dict(r) for r in deep_results],
            "short_results": [self.result_to_dict(r) for r in short_results],
            "long_results": [self.result_to_dict(r) for r in long_results],
            "final_analysis": final_analysis,
            "token_usage": token_usage,
            "metadata": {
                "video_path": video_path,
                "duration_seconds": duration,
                "processing_mode": "pipelined",
                "procedure_type": self.procedure_config.PROCEDURE_NAME,
                "timestamp": datetime.now().isoformat(),
            },
        }
