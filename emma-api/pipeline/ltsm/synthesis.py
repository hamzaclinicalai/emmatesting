"""Post-tier 3-phase pipeline: Consolidation, Verification, Narrative.

Runs after all tiered processing completes to produce the final clinical report.
"""

import asyncio
import json
import logging
from typing import Callable, Optional

from google.genai import types

from config import GEMINI_MODELS, MODEL_CONFIG
from pipeline.ltsm.client import GeminiClient
from pipeline.ltsm.windows import (
    ActiveResult, DeepResult, ShortResult, LongResult, format_time,
)

logger = logging.getLogger(__name__)


class Synthesizer:
    """Handles the 3-phase post-tier pipeline."""

    def __init__(self, client: GeminiClient, procedure_config):
        self.client = client
        self.procedure_config = procedure_config

    # ========================================================================
    # Format methods — prepare tier results for synthesis phases
    # ========================================================================

    def format_all_tier_results(
        self,
        active_results: list[ActiveResult],
        deep_results: list[DeepResult],
        short_results: list[ShortResult],
        long_results: list[LongResult]
    ) -> str:
        """Format ALL tier results with full raw_json for consolidation."""
        sections = []

        # Long-term results (highest priority)
        if long_results:
            sections.append(f"\n=== LONG-TERM SUMMARIES ({len(long_results)} x 15min segments) ===\n")
            for i, r in enumerate(long_results):
                sections.append(f"[Long_{i+1}: {format_time(r.window.start_offset)} - {format_time(r.window.end_offset)}]")
                if r.segment_analysis:
                    sections.append(f"  Analysis: {r.segment_analysis}")
                if r.primary_activity:
                    sections.append(f"  Activity: {r.primary_activity}")
                if r.instruments_detected:
                    sections.append(f"  Instruments: {', '.join(r.instruments_detected)}")
                if r.cpt_codes:
                    sections.append(f"  CPT: {'; '.join([f'{c.code} ({c.justification})' for c in r.cpt_codes])}")
                if r.icd_codes:
                    sections.append(f"  ICD: {'; '.join([f'{c.code} ({c.justification})' for c in r.icd_codes])}")
                if r.raw_json:
                    rj = r.raw_json
                    if rj.get("findings"):
                        sections.append(f"  Findings: {json.dumps(rj['findings'], indent=None)}")
                    if rj.get("interventions"):
                        sections.append(f"  Interventions: {json.dumps(rj['interventions'], indent=None)}")
                    if rj.get("negative_findings"):
                        sections.append(f"  Negative findings: {json.dumps(rj['negative_findings'], indent=None)}")
                    if rj.get("compartment_completeness"):
                        sections.append(f"  Compartment completeness: {json.dumps(rj['compartment_completeness'], indent=None)}")
                    if rj.get("standard_of_care"):
                        sections.append(f"  Standard of care: {json.dumps(rj['standard_of_care'], indent=None)}")
                    if rj.get("positioning"):
                        sections.append(f"  Positioning: {rj['positioning']}")
                    if rj.get("tourniquet_time_estimate"):
                        sections.append(f"  Tourniquet time: {rj['tourniquet_time_estimate']}")
                    if rj.get("lesions"):
                        sections.append(f"  Lesions: {json.dumps(rj['lesions'], indent=None)}")
                    if rj.get("landmarks_reached"):
                        sections.append(f"  Landmarks: {json.dumps(rj['landmarks_reached'], indent=None)}")
                sections.append("")

        # Short-term results
        if short_results:
            sections.append(f"\n=== SHORT-TERM SUMMARIES ({len(short_results)} x 5min segments) ===\n")
            for i, r in enumerate(short_results):
                sections.append(f"[Short_{i+1}: {format_time(r.window.start_offset)} - {format_time(r.window.end_offset)}]")
                if r.segment_analysis:
                    sections.append(f"  Analysis: {r.segment_analysis}")
                if r.primary_activity:
                    sections.append(f"  Activity: {r.primary_activity}")
                if r.instruments_detected:
                    sections.append(f"  Instruments: {', '.join(r.instruments_detected)}")
                if r.raw_json:
                    rj = r.raw_json
                    if rj.get("compartments_examined"):
                        sections.append(f"  Compartments examined: {json.dumps(rj['compartments_examined'], indent=None)}")
                    if rj.get("cumulative_negative_findings"):
                        sections.append(f"  Cumulative negative findings: {json.dumps(rj['cumulative_negative_findings'], indent=None)}")
                sections.append("")

        # Deep results (full, not truncated)
        if deep_results:
            sections.append(f"\n=== DEEP OBSERVATIONS ({len(deep_results)} x 60s segments) ===\n")
            for i, r in enumerate(deep_results):
                sections.append(f"[Deep_{i+1}: {format_time(r.window.start_offset)} - {format_time(r.window.end_offset)}]")
                if r.brief_event and r.brief_event != "Procedure continues":
                    sections.append(f"  Event: {r.brief_event}")
                if r.segment_analysis:
                    sections.append(f"  Analysis: {r.segment_analysis}")
                if r.anatomical_location:
                    sections.append(f"  Location: {r.anatomical_location}")
                if r.instruments_detected:
                    sections.append(f"  Instruments: {', '.join(r.instruments_detected)}")
                if r.safety_flags:
                    sections.append(f"  Safety flags: {', '.join(r.safety_flags)}")
                if r.raw_json:
                    rj = r.raw_json
                    if rj.get("pathology_detail"):
                        sections.append(f"  Pathology detail: {json.dumps(rj['pathology_detail'], indent=None)}")
                    if rj.get("negative_findings"):
                        sections.append(f"  Negative findings: {json.dumps(rj['negative_findings'], indent=None)}")
                    if rj.get("loose_bodies"):
                        sections.append(f"  Loose bodies: {rj['loose_bodies']}")
                    if rj.get("diagnostic_vs_intervention"):
                        sections.append(f"  Phase: {rj['diagnostic_vs_intervention']}")
                    if rj.get("lesion_observed"):
                        sections.append(f"  Lesion observed: {json.dumps(rj['lesion_observed'], indent=None)}")
                    if rj.get("intervention_observed"):
                        sections.append(f"  Intervention observed: {json.dumps(rj['intervention_observed'], indent=None)}")
                    if rj.get("landmark_identified"):
                        sections.append(f"  Landmark: {rj['landmark_identified']}")
                    if rj.get("osd_data"):
                        sections.append(f"  OSD: {json.dumps(rj['osd_data'], indent=None)}")
                sections.append("")

        # Active results (only those with useful structured data)
        if active_results:
            sections.append(f"\n=== ACTIVE OBSERVATIONS ({len(active_results)} x 15s segments) ===\n")
            for i, r in enumerate(active_results):
                has_useful_data = False
                if r.raw_json:
                    rj = r.raw_json
                    has_useful_data = bool(
                        rj.get("structures_visualized") or
                        rj.get("positioning_setup") or
                        rj.get("landmark_identified") or
                        r.safety_flags
                    )
                if has_useful_data or r.safety_flags:
                    sections.append(f"[Active_{i+1}: {format_time(r.window.start_offset)} - {format_time(r.window.end_offset)}]")
                    if r.segment_analysis:
                        sections.append(f"  Analysis: {r.segment_analysis}")
                    if r.safety_flags:
                        sections.append(f"  Safety flags: {', '.join(r.safety_flags)}")
                    if r.raw_json:
                        rj = r.raw_json
                        if rj.get("structures_visualized"):
                            sections.append(f"  Structures: {', '.join(rj['structures_visualized'])}")
                        if rj.get("positioning_setup"):
                            sections.append(f"  Positioning: {rj['positioning_setup']}")
                        if rj.get("landmark_identified"):
                            sections.append(f"  Landmark: {rj['landmark_identified']}")
                    sections.append("")

        return "\n".join(sections)

    def _format_consolidated_for_verification(self, consolidated: dict) -> str:
        """Convert consolidated dict to readable text for verification prompt."""
        lines = []

        findings = consolidated.get("findings", []) or consolidated.get("lesions", [])
        if findings:
            lines.append(f"FINDINGS ({len(findings)}):")
            for f in findings:
                fid = f.get("id", "?")
                loc_raw = f.get("location", "")
                loc_segment = loc_raw.get("segment", "?") if isinstance(loc_raw, dict) else str(loc_raw) if loc_raw else "?"
                structure = f.get("structure", loc_segment)
                desc = f.get("description", "")
                classification = f.get("classification", "")
                location = loc_raw
                if isinstance(location, dict):
                    location = location.get("segment", "")
                ts = f.get("timestamp", f.get("timestamp_first_seen", "?"))
                grade = f.get("outerbridge_grade", "")
                morph = f.get("morphology", {})
                if morph:
                    paris = morph.get("paris", "")
                    size = morph.get("size_mm", "")
                    if paris:
                        desc = f"{paris} {desc}" if desc else paris
                    if size:
                        desc = f"{desc}, {size}mm" if desc else f"{size}mm"
                line = f"  {fid}: {structure} — {desc}"
                if classification:
                    line += f" [{classification}]"
                if location:
                    line += f" at {location}"
                if grade:
                    line += f" (Outerbridge {grade})"
                line += f" @ {ts}"
                lines.append(line)
        else:
            lines.append("FINDINGS: None reported")

        interventions = consolidated.get("interventions", [])
        if interventions:
            lines.append(f"\nINTERVENTIONS ({len(interventions)}):")
            for intv in interventions:
                iid = intv.get("id", "?")
                fid = intv.get("finding_id", intv.get("lesion_id", ""))
                tech = intv.get("technique", "")
                if isinstance(tech, dict):
                    tech = tech.get("type", str(tech))
                details = intv.get("details", "")
                ts_start = intv.get("timestamp_start", "?")
                ts_end = intv.get("timestamp_end", "?")
                instruments = intv.get("instruments_used", [])
                line = f"  {iid}: {tech}"
                if fid:
                    line += f" on {fid}"
                if details:
                    line += f" — {details}"
                if instruments:
                    line += f" (instruments: {', '.join(instruments)})"
                line += f" @ {ts_start}-{ts_end}"
                lines.append(line)
        else:
            lines.append("\nINTERVENTIONS: None reported")

        neg = consolidated.get("negative_findings", [])
        if neg:
            lines.append(f"\nNEGATIVE FINDINGS ({len(neg)}):")
            for n in neg:
                lines.append(f"  - {n}")

        comp = consolidated.get("compartment_completeness", {})
        if comp:
            lines.append(f"\nCOMPARTMENT COMPLETENESS:")
            for k, v in comp.items():
                lines.append(f"  {k}: {v}")

        soc = consolidated.get("standard_of_care", {})
        if soc:
            lines.append(f"\nSTANDARD OF CARE:")
            for k, v in soc.items():
                lines.append(f"  {k}: {v}")

        pos = consolidated.get("positioning", {})
        if pos:
            lines.append(f"\nPOSITIONING: {json.dumps(pos)}")

        peri = consolidated.get("perioperative", {})
        if peri:
            lines.append(f"\nPERIOPERATIVE: {json.dumps(peri)}")

        billing = consolidated.get("billing_codes", {})
        if billing:
            lines.append(f"\nBILLING CODES:")
            for c in billing.get("cpt_codes", []):
                lines.append(f"  CPT {c.get('code', '?')}: {c.get('justification', '')}")
            for c in billing.get("icd10_codes", []):
                lines.append(f"  ICD {c.get('code', '?')}: {c.get('justification', '')}")

        qm = consolidated.get("quality_metrics", {})
        if qm:
            lines.append(f"\nQUALITY METRICS: {json.dumps(qm)}")
        timeline = consolidated.get("timeline", {})
        if timeline:
            lines.append(f"\nTIMELINE: {json.dumps(timeline)}")
        equipment = consolidated.get("equipment", {})
        if equipment:
            lines.append(f"\nEQUIPMENT: {json.dumps(equipment)}")

        return "\n".join(lines)

    def _format_verified_for_narrative(self, verified: dict) -> str:
        """Convert verified data dict to readable text for narrative prompt."""
        lines = []

        findings = verified.get("verified_findings", verified.get("verified_lesions", verified.get("findings", [])))
        if findings:
            lines.append(f"VERIFIED FINDINGS ({len(findings)}):")
            for f in findings:
                fid = f.get("id", "?")
                structure = f.get("structure", "")
                if not structure:
                    loc = f.get("location", {})
                    structure = loc.get("segment", "?") if isinstance(loc, dict) else str(loc)
                desc = f.get("description", "")
                classification = f.get("classification", "")
                location = f.get("location", "")
                if isinstance(location, dict):
                    location = location.get("segment", "")
                grade = f.get("outerbridge_grade", "")
                morph = f.get("morphology", {})
                if morph:
                    paris = morph.get("paris", "")
                    size = morph.get("size_mm", "")
                    if paris:
                        desc = f"{paris} {desc}" if desc else paris
                    if size:
                        desc = f"{desc}, {size}mm" if desc else f"{size}mm"
                line = f"  {fid}: {structure} — {desc}"
                if classification:
                    line += f" [{classification}]"
                if location:
                    line += f" at {location}"
                if grade:
                    line += f" (Outerbridge {grade})"
                note = f.get("verification_note", "")
                if note:
                    line += f" | Note: {note}"
                lines.append(line)
        else:
            lines.append("VERIFIED FINDINGS: None")

        interventions = verified.get("verified_interventions", verified.get("interventions", []))
        if interventions:
            lines.append(f"\nVERIFIED INTERVENTIONS ({len(interventions)}):")
            for intv in interventions:
                iid = intv.get("id", "?")
                fid = intv.get("finding_id", intv.get("lesion_id", ""))
                tech = intv.get("technique", "")
                if isinstance(tech, dict):
                    tech = tech.get("type", str(tech))
                details = intv.get("details", "")
                ts_start = intv.get("timestamp_start", "?")
                ts_end = intv.get("timestamp_end", "?")
                samples = intv.get("samples_count", None)
                biopsy_type = intv.get("biopsy_type", "")
                line = f"  {iid}: {tech}"
                if fid:
                    line += f" on {fid}"
                if details:
                    line += f" — {details}"
                if biopsy_type:
                    line += f" ({biopsy_type})"
                if samples:
                    line += f" [{samples} samples]"
                line += f" @ {ts_start}-{ts_end}"
                lines.append(line)
        else:
            lines.append("\nVERIFIED INTERVENTIONS: None")

        neg = verified.get("verified_negative_findings", verified.get("negative_findings", []))
        if neg:
            lines.append(f"\nVERIFIED NEGATIVE FINDINGS ({len(neg)}):")
            for n in neg:
                lines.append(f"  - {n}")

        missed = verified.get("missed_findings", [])
        if missed:
            lines.append(f"\nMISSED FINDINGS ({len(missed)}):")
            for m in missed:
                lines.append(f"  - {m.get('id', '?')}: {m.get('structure', m.get('location', '?'))} — {m.get('description', '')}")

        rejections = verified.get("rejections", [])
        if rejections:
            lines.append(f"\nREJECTED CLAIMS ({len(rejections)}):")
            for r in rejections:
                lines.append(f"  - {r.get('id', '?')}: {r.get('observation', '')}")

        comp = verified.get("compartment_completeness", {})
        if comp:
            lines.append(f"\nCOMPARTMENT COMPLETENESS:")
            for k, v in comp.items():
                if isinstance(v, dict):
                    lines.append(f"  {k}: inspected={v.get('inspected', '?')}, confidence={v.get('confidence', '?')}")
                else:
                    lines.append(f"  {k}: {v}")

        soc = verified.get("standard_of_care", {})
        if soc:
            lines.append(f"\nSTANDARD OF CARE:")
            for k, v in soc.items():
                lines.append(f"  {k}: {v}")

        pos = verified.get("positioning", {})
        if pos:
            lines.append(f"\nPOSITIONING: {json.dumps(pos)}")

        peri = verified.get("perioperative", {})
        if peri:
            lines.append(f"\nPERIOPERATIVE: {json.dumps(peri)}")

        billing = verified.get("billing_codes", {})
        if billing:
            lines.append(f"\nBILLING CODES:")
            for c in billing.get("cpt_codes", []):
                lines.append(f"  CPT {c.get('code', '?')}: {c.get('justification', '')}")
            for c in billing.get("icd10_codes", []):
                lines.append(f"  ICD {c.get('code', '?')}: {c.get('justification', '')}")

        qm = verified.get("quality_metrics", {})
        if qm:
            lines.append(f"\nQUALITY METRICS: {json.dumps(qm)}")
        timeline = verified.get("timeline", {})
        if timeline:
            lines.append(f"\nTIMELINE: {json.dumps(timeline)}")

        return "\n".join(lines)

    # ========================================================================
    # 3-Phase Pipeline
    # ========================================================================

    async def consolidate(
        self,
        all_tier_context: str,
        video_duration: float,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Optional[dict]:
        """Phase 1: Consolidate all tier data into a single canonical report (text-only)."""
        self.client.log(f"Phase 1: Consolidation — {len(all_tier_context)} chars of tier context")
        if progress_callback:
            progress_callback("Phase 1/3: Consolidating tier observations...")

        minutes = int(video_duration // 60)
        seconds = int(video_duration % 60)
        video_duration_formatted = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"

        prompt = self.procedure_config.CONSOLIDATION_PROMPT.format(
            video_duration_formatted=video_duration_formatted,
            video_duration_seconds=video_duration,
            all_tier_context=all_tier_context,
        )

        try:
            async def operation():
                response = await asyncio.to_thread(
                    self.client.client.models.generate_content,
                    model=GEMINI_MODELS["CONSOLIDATION"],
                    contents=[
                        types.Content(
                            role="user",
                            parts=[types.Part(text=prompt)]
                        )
                    ],
                    config=types.GenerateContentConfig(
                        temperature=MODEL_CONFIG["consolidation"]["temperature"],
                        top_p=MODEL_CONFIG["consolidation"]["top_p"],
                        max_output_tokens=MODEL_CONFIG["consolidation"]["max_output_tokens"],
                        response_mime_type="application/json",
                    )
                )
                return response

            response = await self.client.with_retry(operation, "Consolidation")
            self.client.track_usage(response, GEMINI_MODELS["CONSOLIDATION"], tier="consolidation")

            result = self.client.safe_parse_json(response.text)
            findings = result.get("findings", result.get("lesions", []))
            interventions = result.get("interventions", [])
            neg = result.get("negative_findings", [])
            self.client.log(f"Consolidation complete: {len(findings)} findings, {len(interventions)} interventions, {len(neg)} negative findings")
            return result

        except Exception as e:
            self.client.log(f"Consolidation failed: {e}")
            return None

    async def verify(
        self,
        file_uri: str,
        mime_type: str,
        consolidated: dict,
        video_duration: float,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Optional[dict]:
        """Phase 2: Verify consolidated report against full video (single video pass)."""
        self.client.log("Phase 2: Verification — single full-video pass")
        if progress_callback:
            progress_callback("Phase 2/3: Verifying against video...")

        minutes = int(video_duration // 60)
        seconds = int(video_duration % 60)
        video_duration_formatted = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"

        consolidated_text = self._format_consolidated_for_verification(consolidated)

        prompt = self.procedure_config.VERIFICATION_PROMPT.format(
            video_duration_formatted=video_duration_formatted,
            video_duration_seconds=video_duration,
            consolidated_text=consolidated_text,
        )

        try:
            async def operation():
                response = await asyncio.to_thread(
                    self.client.client.models.generate_content,
                    model=GEMINI_MODELS["VERIFICATION"],
                    contents=[
                        types.Content(
                            role="user",
                            parts=[
                                types.Part(
                                    file_data=types.FileData(
                                        file_uri=file_uri,
                                        mime_type=mime_type
                                    )
                                ),
                                types.Part(text=prompt),
                            ]
                        )
                    ],
                    config=types.GenerateContentConfig(
                        temperature=MODEL_CONFIG["verification"]["temperature"],
                        top_p=MODEL_CONFIG["verification"]["top_p"],
                        max_output_tokens=MODEL_CONFIG["verification"]["max_output_tokens"],
                        response_mime_type="application/json",
                    )
                )
                return response

            response = await self.client.with_retry(operation, "Verification")
            self.client.track_usage(response, GEMINI_MODELS["VERIFICATION"], tier="verification")

            result = self.client.safe_parse_json(response.text)
            verified_findings = result.get("verified_findings", result.get("verified_lesions", []))
            verified_intv = result.get("verified_interventions", [])
            rejections = result.get("rejections", [])
            missed = result.get("missed_findings", [])
            self.client.log(f"Verification complete: {len(verified_findings)} findings verified, "
                            f"{len(verified_intv)} interventions verified, "
                            f"{len(rejections)} rejected, {len(missed)} missed")
            return result

        except Exception as e:
            self.client.log(f"Verification failed: {e}")
            return None

    async def narrate(
        self,
        verified: dict,
        video_duration: float,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Optional[str]:
        """Phase 3: Generate clinical narrative from verified data (text-only)."""
        self.client.log("Phase 3: Narrative — text-only from verified data")
        if progress_callback:
            progress_callback("Phase 3/3: Generating clinical narrative...")

        minutes = int(video_duration // 60)
        seconds = int(video_duration % 60)
        video_duration_formatted = f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"

        verified_text = self._format_verified_for_narrative(verified)

        prompt = self.procedure_config.NARRATIVE_PROMPT.format(
            video_duration_formatted=video_duration_formatted,
            verified_text=verified_text,
        )

        try:
            async def operation():
                response = await asyncio.to_thread(
                    self.client.client.models.generate_content,
                    model=GEMINI_MODELS["NARRATIVE"],
                    contents=[
                        types.Content(
                            role="user",
                            parts=[types.Part(text=prompt)]
                        )
                    ],
                    config=types.GenerateContentConfig(
                        temperature=MODEL_CONFIG["narrative"]["temperature"],
                        top_p=MODEL_CONFIG["narrative"]["top_p"],
                        max_output_tokens=MODEL_CONFIG["narrative"]["max_output_tokens"],
                        response_mime_type="application/json",
                    )
                )
                return response

            response = await self.client.with_retry(operation, "Narrative")
            self.client.track_usage(response, GEMINI_MODELS["NARRATIVE"], tier="narrative")

            result = self.client.safe_parse_json(response.text)
            summary = result.get("procedure_summary", "")
            if summary:
                self.client.log(f"Narrative complete: {len(summary)} chars")
                return summary
            else:
                self.client.log("Narrative returned empty")
                return None

        except Exception as e:
            self.client.log(f"Narrative failed: {e}")
            return None

    def build_final_analysis(
        self,
        consolidated: dict,
        verified: dict,
        narrative: Optional[str],
        active_results: list[ActiveResult],
        deep_results: list[DeepResult]
    ) -> dict:
        """Build final_analysis dict from verification output."""

        # Extract verified findings (filter to verified=true) + missed findings
        verified_findings = [
            f for f in verified.get("verified_findings", verified.get("verified_lesions", []))
            if f.get("verified", True)
        ]
        missed_findings = verified.get("missed_findings", [])
        all_findings = verified_findings + missed_findings

        # Extract verified interventions (filter to verified=true)
        verified_interventions = [
            i for i in verified.get("verified_interventions", [])
            if i.get("verified", True)
        ]

        # Build major events from verified interventions
        major_events = []
        for intv in verified_interventions:
            tech = intv.get("technique", "")
            if isinstance(tech, dict):
                tech = tech.get("type", str(tech))
            fid = intv.get("finding_id", intv.get("lesion_id", ""))
            desc = f"{tech}"
            if fid:
                desc += f" on {fid}"
            if intv.get("details"):
                desc += f" — {intv['details']}"
            major_events.append({
                "timestamp": intv.get("timestamp_start", ""),
                "description": desc
            })

        # Instruments from consolidated report
        instruments = consolidated.get("instruments_detected", [])

        # Safety flags from tier data (Active/Deep, with timestamps),
        # filtered against verification rejections to avoid inconsistencies
        rejections = verified.get("rejections", [])
        rejected_terms = set()
        for rej in rejections:
            # Extract key terms from rejected claims to filter matching safety flags
            for field in ("claimed", "description", "observation"):
                text = (rej.get(field, "") or "").lower()
                if text:
                    rejected_terms.add(text)

        def _flag_rejected(flag: str) -> bool:
            """Check if a safety flag corresponds to a rejected finding."""
            flag_lower = flag.lower()
            for term in rejected_terms:
                # Check if the flag topic appears in a rejection
                if flag_lower in term or term in flag_lower:
                    return True
            return False

        flags_with_timestamps: dict[str, str] = {}
        for a in active_results:
            for flag in a.safety_flags:
                if flag and flag not in flags_with_timestamps:
                    flags_with_timestamps[flag] = format_time(a.window.start_offset)
        for d in deep_results:
            for flag in d.safety_flags:
                if flag and flag not in flags_with_timestamps:
                    flags_with_timestamps[flag] = format_time(d.window.start_offset)
        safety_flags = [
            {"timestamp": ts, "flag": flag}
            for flag, ts in flags_with_timestamps.items()
            if not _flag_rejected(flag)
        ]

        # Negative findings from verification
        negative_findings = verified.get("verified_negative_findings",
                                          verified.get("negative_findings",
                                                       consolidated.get("negative_findings", [])))

        # Compartment completeness from verification (with confidence)
        compartment_completeness = verified.get("compartment_completeness",
                                                 consolidated.get("compartment_completeness", {}))

        # Standard of care from verification
        standard_of_care = verified.get("standard_of_care",
                                         consolidated.get("standard_of_care", {}))

        # Positioning from verification
        positioning = verified.get("positioning", consolidated.get("positioning", {}))

        # Perioperative from verification
        perioperative = verified.get("perioperative", consolidated.get("perioperative", {}))

        # Billing codes from verification — filter out rejected codes and clean justification text
        billing_codes = verified.get("billing_codes", consolidated.get("billing_codes", {}))

        def _is_rejected(code_entry: dict) -> bool:
            """Check if a billing code was rejected by verification."""
            justification = (code_entry.get("justification", "") or "").upper()
            return justification.startswith("REJECTED") or "INCORRECT" in justification

        def _clean_justification(justification: str) -> str:
            """Strip verification prefixes (VERIFIED/CONFIRMED) from justification text."""
            import re
            return re.sub(r"^(VERIFIED|CONFIRMED)[.\s:—–-]*", "", justification, flags=re.IGNORECASE).strip()

        cpt_codes = [
            {"code": c.get("code", ""), "description": c.get("description", ""), "justification": _clean_justification(c.get("justification", ""))}
            for c in billing_codes.get("cpt_codes", [])
            if not _is_rejected(c)
        ]
        icd_codes = [
            {"code": c.get("code", ""), "description": c.get("description", ""), "justification": _clean_justification(c.get("justification", ""))}
            for c in billing_codes.get("icd10_codes", [])
            if not _is_rejected(c)
        ]

        # Reconciliation metadata
        rejections = verified.get("rejections", [])
        reconciliation = {
            "verified_findings": len(verified_findings),
            "verified_interventions": len(verified_interventions),
            "missed_findings": len(missed_findings),
            "rejections": rejections,
        }

        result = {
            "procedure_summary": narrative or "Procedure analysis completed.",
            "findings": all_findings,
            "lesions": all_findings,
            "interventions": verified_interventions,
            "major_events": major_events,
            "instruments_detected": instruments,
            "safety_flags": safety_flags,
            "negative_findings": negative_findings,
            "compartment_completeness": compartment_completeness,
            "standard_of_care": standard_of_care,
            "positioning": positioning,
            "perioperative": perioperative,
            "billing_codes": billing_codes,
            "icd_codes": icd_codes,
            "cpt_codes": cpt_codes,
            "reconciliation": reconciliation,
        }

        # Pass through procedure-specific fields
        for key in ["quality_metrics", "timeline", "equipment"]:
            if verified.get(key):
                result[key] = verified[key]
            elif consolidated.get(key):
                result[key] = consolidated[key]

        return result
