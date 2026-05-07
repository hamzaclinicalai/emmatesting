"""Window calculation, timing utilities, and data classes for LTSM analysis."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from config import TIMING


@dataclass
class VideoSource:
    """Represents a video source (local file or GCS URI)."""
    uri: str
    mime_type: str
    duration_seconds: float
    is_gcs: bool = False
    file_name: Optional[str] = None


@dataclass
class LTSMWindow:
    """Represents a time window for analysis."""
    start_offset: float  # seconds
    end_offset: float    # seconds
    index: int


@dataclass
class BillingCode:
    """A billing code with justification."""
    code: str
    justification: str = ""


@dataclass
class ActiveResult:
    """Result from Active Thinking (15s) tier."""
    window: LTSMWindow
    segment_analysis: str = ""
    primary_activity: str = ""
    anatomical_location: str = ""
    instruments_detected: list[str] = field(default_factory=list)
    safety_flags: list[str] = field(default_factory=list)
    raw_json: Optional[dict] = None


@dataclass
class DeepResult:
    """Result from Deep Thought (60s) tier."""
    window: LTSMWindow
    segment_analysis: str = ""
    primary_activity: str = ""
    anatomical_location: str = ""
    instruments_detected: list[str] = field(default_factory=list)
    safety_flags: list[str] = field(default_factory=list)
    brief_event: str = "Procedure continues"
    active_context: list[ActiveResult] = field(default_factory=list)
    raw_json: Optional[dict] = None


@dataclass
class ShortResult:
    """Result from Short-Term (5min) tier."""
    window: LTSMWindow
    segment_analysis: str = ""
    primary_activity: str = ""
    anatomical_location: str = ""
    instruments_detected: list[str] = field(default_factory=list)
    safety_flags: list[str] = field(default_factory=list)
    deep_results_count: int = 0
    raw_json: Optional[dict] = None


@dataclass
class LongResult:
    """Result from Long-Term (15min) tier."""
    window: LTSMWindow
    segment_analysis: str = ""
    primary_activity: str = ""
    anatomical_location: str = ""
    instruments_detected: list[str] = field(default_factory=list)
    safety_flags: list[str] = field(default_factory=list)
    icd_codes: list[BillingCode] = field(default_factory=list)
    cpt_codes: list[BillingCode] = field(default_factory=list)
    deep_results_count: int = 0
    short_results_count: int = 0
    raw_json: Optional[dict] = None


def format_time(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def calculate_windows(video_duration: float, window_size: int) -> list[LTSMWindow]:
    """Calculate windows for a given tier."""
    windows = []
    current_start = 0.0
    index = 0

    while current_start < video_duration:
        end_offset = min(current_start + window_size, video_duration)
        windows.append(LTSMWindow(
            start_offset=current_start,
            end_offset=end_offset,
            index=index
        ))
        current_start = end_offset
        index += 1

    return windows


def calculate_all_tier_windows(video_duration: float) -> dict[str, list[LTSMWindow]]:
    """Calculate all tier windows for a video."""
    return {
        "active": calculate_windows(video_duration, TIMING["ACTIVE_WINDOW"]),
        "deep": calculate_windows(video_duration, TIMING["DEEP_WINDOW"]),
        "short": calculate_windows(video_duration, TIMING["SHORT_WINDOW"]),
        "long": calculate_windows(video_duration, TIMING["LONG_WINDOW"]),
    }


def find_results_in_window(results: list, window_start: float, window_end: float) -> list:
    """Find results within a time window."""
    return [
        r for r in results
        if r.window.start_offset >= window_start and r.window.end_offset <= window_end
    ]


def get_mime_type(file_path: str) -> str:
    """Get MIME type from file extension."""
    ext = Path(file_path).suffix.lower()
    mime_types = {
        ".webm": "video/webm",
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".avi": "video/x-msvideo",
        ".mkv": "video/x-matroska",
    }
    return mime_types.get(ext, "video/mp4")


def merge_unique_strings(*arrays: list[str]) -> list[str]:
    """Merge multiple string arrays into unique values."""
    seen = set()
    result = []
    for arr in arrays:
        for item in arr:
            trimmed = item.strip() if item else ""
            if trimmed and trimmed not in seen:
                seen.add(trimmed)
                result.append(trimmed)
    return result
