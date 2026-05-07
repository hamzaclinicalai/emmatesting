import { ShieldCheck } from "lucide-react";

interface Props {
  negativeFindings: string[];
}

export function NegativeFindings({ negativeFindings }: Props) {
  if (!negativeFindings || negativeFindings.length === 0) return null;

  return (
    <div className="panel-section">
      <h2><ShieldCheck size={14} />Negative Findings</h2>
      <div className="panel-section-body negative-findings">
        {negativeFindings.map((nf, i) => (
          <div key={i} className="negative-finding-item">
            <ShieldCheck size={12} />
            <span>{nf}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
