import { Wrench } from "lucide-react";

interface Props {
  instruments: string[];
}

export function InstrumentsDetected({ instruments }: Props) {
  if (!instruments || instruments.length === 0) return null;

  return (
    <div className="panel-section panel-section--muted">
      <h2><Wrench size={14} />Instruments Detected</h2>
      <div className="panel-section-body instruments-list">
        {instruments.map((inst, i) => (
          <span key={i} className="instrument-tag">{inst}</span>
        ))}
      </div>
    </div>
  );
}
