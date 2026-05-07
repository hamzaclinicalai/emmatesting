import { ShieldCheck, Check, X } from "lucide-react";
import type {
  CriticalViewOfSafety as CVSType,
  GallbladderGrading,
} from "../types";

interface Props {
  cvs?: CVSType;
  gallbladderGrading?: GallbladderGrading;
  conversionToOpen?: { converted: boolean; reason?: string };
  cholangiogramPerformed?: boolean;
}

const PARKLAND_LABELS: Record<number, string> = {
  1: "Normal",
  2: "Minor adhesions",
  3: "Moderate inflammation",
  4: "Severe inflammation",
  5: "Perforation/necrosis",
};

interface Criterion {
  label: string;
  met: boolean | undefined;
}

export function CriticalViewOfSafety({
  cvs,
  gallbladderGrading,
  conversionToOpen,
  cholangiogramPerformed,
}: Props) {
  if (!cvs && !gallbladderGrading && !conversionToOpen && cholangiogramPerformed == null) {
    return null;
  }

  const criteria: Criterion[] = [];
  if (cvs) {
    if (cvs.calot_triangle_cleared != null) {
      criteria.push({ label: "Calot's triangle cleared", met: cvs.calot_triangle_cleared });
    }
    if (cvs.two_structures_identified != null) {
      criteria.push({ label: "Two structures identified", met: cvs.two_structures_identified });
    }
    if (cvs.lower_third_separated != null) {
      criteria.push({ label: "Lower 1/3 separated from liver bed", met: cvs.lower_third_separated });
    }
    if (cvs.doublet_view_documented != null) {
      criteria.push({ label: "Doublet view documented", met: cvs.doublet_view_documented });
    }
  }

  return (
    <div className="panel-section">
      <h2><ShieldCheck size={14} />Critical View of Safety</h2>
      <div className="panel-section-body">
        {criteria.length > 0 && (
          <div className="soc-section">
            <div className="quality-sub-label">Strasberg Criteria</div>
            {criteria.map((c, i) => (
              <div key={i} className={`soc-criterion ${c.met ? "met" : "not-met"}`}>
                <span className="soc-icon">{c.met ? <Check size={12} /> : <X size={12} />}</span>
                <span className="soc-label">{c.label}</span>
              </div>
            ))}
            {cvs?.cvs_achieved != null && (
              <div className={`soc-criterion ${cvs.cvs_achieved ? "met" : "not-met"}`} style={{ marginTop: 4, fontWeight: 600 }}>
                <span className="soc-icon">{cvs.cvs_achieved ? <Check size={12} /> : <X size={12} />}</span>
                <span className="soc-label">CVS Achieved</span>
              </div>
            )}
            {cvs?.notes && (
              <div className="soc-justification" style={{ marginTop: 4 }}>{cvs.notes}</div>
            )}
          </div>
        )}

        {gallbladderGrading && gallbladderGrading.parkland_grade != null && (
          <div className="soc-section">
            <div className="quality-sub-label">Gallbladder Grading (Parkland)</div>
            <div className="soc-kv-grid">
              <div className="soc-kv">
                <span className="soc-kv-label">Grade</span>
                <span className="soc-kv-value">
                  {gallbladderGrading.parkland_grade}/5
                  {PARKLAND_LABELS[gallbladderGrading.parkland_grade] && (
                    <> — {PARKLAND_LABELS[gallbladderGrading.parkland_grade]}</>
                  )}
                </span>
              </div>
              {gallbladderGrading.inflammation_severity && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Inflammation</span>
                  <span className="soc-kv-value">{gallbladderGrading.inflammation_severity}</span>
                </div>
              )}
              {gallbladderGrading.adhesion_severity && (
                <div className="soc-kv">
                  <span className="soc-kv-label">Adhesions</span>
                  <span className="soc-kv-value">{gallbladderGrading.adhesion_severity}</span>
                </div>
              )}
            </div>
          </div>
        )}

        {conversionToOpen != null && (
          <div className="soc-section">
            <div className="quality-sub-label">Conversion</div>
            <div className={`soc-criterion ${conversionToOpen.converted ? "not-met" : "met"}`}>
              <span className="soc-icon">
                {conversionToOpen.converted ? <X size={12} /> : <Check size={12} />}
              </span>
              <span className="soc-label">
                {conversionToOpen.converted ? "Converted to open" : "Completed laparoscopically"}
              </span>
            </div>
            {conversionToOpen.converted && conversionToOpen.reason && (
              <div className="soc-justification">{conversionToOpen.reason}</div>
            )}
          </div>
        )}

        {cholangiogramPerformed != null && (
          <div className="soc-section">
            <div className="quality-sub-label">Cholangiogram</div>
            <div className="soc-criterion met">
              <span className="soc-icon">
                {cholangiogramPerformed ? <Check size={12} /> : <X size={12} />}
              </span>
              <span className="soc-label">
                {cholangiogramPerformed ? "IOC performed" : "No IOC performed"}
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
