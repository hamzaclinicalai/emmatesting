/**
 * Field of Use (FOU) configuration.
 *
 * Each FOU maps to a separate executable with a scoped procedure dropdown.
 * Build-time selection via VITE_FIELD_OF_USE env var.
 *
 * Procedures with value: null are shown in the dropdown but disabled (coming soon).
 * Procedures with a string value map to a backend schema key in emma-api/procedures/.
 */

export interface ProcedureOption {
  value: string | null;
  label: string;
}

export interface FieldOfUse {
  id: string;
  label: string;
  procedures: ProcedureOption[];
}

export const FIELDS_OF_USE: Record<string, FieldOfUse> = {
  arthro_ortho: {
    id: "arthro_ortho",
    label: "Orthopedic & Arthroscopic",
    procedures: [
      { value: "general_ortho", label: "General Orthopedic" },
      { value: "ortho", label: "Knee Arthroscopy" },
      { value: "shoulder_arthroscopy", label: "Shoulder Arthroscopy" },
      { value: "hip_arthroscopy", label: "Hip Arthroscopy" },
      { value: "ankle_arthroscopy", label: "Ankle Arthroscopy" },
      { value: "cartilage_restoration", label: "Cartilage Restoration" },
    ],
  },

  mako_robotics: {
    id: "mako_robotics",
    label: "Orthopedic Robotics (Mako)",
    procedures: [
      { value: "general_robotic", label: "General Robotic" },
      { value: "mako_tka", label: "Robotic Total Knee Arthroplasty" },
      { value: "mako_tha", label: "Robotic Total Hip Arthroplasty" },
      { value: "mako_partial_knee", label: "Partial Knee Replacement (Uni)" },
    ],
  },

  general_surgery: {
    id: "general_surgery",
    label: "General Surgery (Laparoscopic)",
    procedures: [
      { value: "general_laparoscopic", label: "General Laparoscopic" },
      { value: "cholecystectomy", label: "Lap Cholecystectomy" },
      { value: "lap_appendectomy", label: "Lap Appendectomy" },
      { value: "lap_hernia", label: "Lap Hernia Repair" },
      { value: "lap_colectomy", label: "Lap Colectomy" },
      { value: null, label: "Bariatric" },
    ],
  },

  flexible_endoscopy: {
    id: "flexible_endoscopy",
    label: "Flexible Endoscopy",
    procedures: [
      { value: "general_endoscopy", label: "General Endoscopy" },
      { value: "endoscopy", label: "Colonoscopy" },
      { value: "endoscopy", label: "EGD" },
      { value: "bronchoscopy", label: "Bronchoscopy" },
      { value: "cystoscopy", label: "Cystoscopy" },
    ],
  },

  igt: {
    id: "igt",
    label: "Image-Guided Therapy (IGT)",
    procedures: [
      { value: "general_angiography", label: "General IGT" },
      { value: "angiography", label: "Coronary Angiography / PCI" },
      { value: null, label: "Peripheral Vascular" },
      { value: null, label: "Embolization" },
      { value: null, label: "TAVR" },
    ],
  },

  ophthalmic: {
    id: "ophthalmic",
    label: "Ophthalmic & Microsurgical",
    procedures: [
      { value: "general_ophthalmic", label: "General Ophthalmic" },
      { value: "cataract", label: "Cataract Surgery" },
      { value: "vitreoretinal", label: "Vitrectomy" },
      { value: null, label: "Glaucoma" },
      { value: null, label: "Corneal Transplant" },
    ],
  },

  pocus: {
    id: "pocus",
    label: "Point-of-Care Ultrasound",
    procedures: [
      { value: "pocus_cardiac", label: "Cardiac / Hemodynamic POCUS" },
      { value: null, label: "Lung / Thoracic POCUS" },
      { value: null, label: "FAST / eFAST Trauma" },
      { value: null, label: "DVT Compression Ultrasound" },
      { value: null, label: "Abdominal Aorta / AAA" },
      { value: null, label: "Procedure Guidance" },
    ],
  },
};

const DEFAULT_FOU = "flexible_endoscopy";

export function getActiveFieldOfUse(): FieldOfUse {
  const fouId = import.meta.env.VITE_FIELD_OF_USE || DEFAULT_FOU;
  return FIELDS_OF_USE[fouId] || FIELDS_OF_USE[DEFAULT_FOU];
}

export function getDefaultProcedure(fou: FieldOfUse): string | null {
  const first = fou.procedures.find((p) => p.value !== null);
  return first?.value ?? null;
}