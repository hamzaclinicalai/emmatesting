import type { FrameStats, FrameAnalysisResult } from "../types";

interface Props {
  stats: FrameStats | null;
  analysis: FrameAnalysisResult | null;
}

export function VideoIntel({ analysis }: Props) {
  if (!analysis || analysis.text.length === 0) return null;

  return (
    <div className="video-intel">
      <div className="intel-section">
        <div className="intel-heading">OCR Text</div>
        <div className="ocr-list">
          {analysis.text.map((region, i) => (
            <div key={i} className="ocr-item">
              <span className="ocr-text">{region.text}</span>
              <span className="ocr-conf">{(region.confidence * 100).toFixed(0)}%</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
