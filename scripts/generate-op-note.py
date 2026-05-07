#!/usr/bin/env python3
"""Generate an operative note PDF from analysis database."""
import re
import sqlite3
import json

from fpdf import FPDF

ANALYSIS_ID = "2ff0c8e7-d877-4620-89e6-01ab953fe3a9"
DB_PATH = "C:/Users/mna27/AppData/Roaming/com.emma.general-surgery/emma.db"
OUT_PATH = "C:/Users/mna27/Downloads/emma-tauri/videos/operative_note.pdf"


def sanitize(text):
    t = str(text)
    t = (
        t.replace("\u2014", "--")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2022", "-")
        .replace("\u2026", "...")
        .replace("\u2192", "->")
    )
    t = re.sub(r"\s+", " ", t).strip()
    t = t.encode("latin-1", errors="replace").decode("latin-1")
    return t


class OpNote(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(30, 30, 30)
        self.cell(30, 8, "EMMA\xae", new_x="RIGHT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(110, 110, 110)
        self.cell(80, 8, "AI-Generated Operative Note", new_x="RIGHT")
        self.set_font("Helvetica", "B", 6.5)
        self.set_text_color(180, 40, 40)
        self.cell(0, 8, "DRAFT - MUST BE VERIFIED", align="R")
        self.ln(10)
        self.set_draw_color(200, 200, 200)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(110, 110, 110)
        self.cell(20, 5, "CONFIDENTIAL")
        self.set_font("Helvetica", "", 7)
        self.set_text_color(110, 110, 110)
        self.cell(
            0,
            5,
            "AI-Generated - Must be reviewed and signed by the attending surgeon",
            align="C",
        )
        self.set_x(170)
        self.cell(0, 5, f"{self.page_no()}/{{nb}}", align="R")

    def field(self, label, value):
        self.check_page_break(12)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(30, 30, 30)
        self.cell(0, 5, label.upper())
        self.ln(5.5)
        self.set_font("Helvetica", "", 9)
        self.multi_cell(0, 4.5, sanitize(value), align="L")
        self.ln(3)

    def field_short(self, label, value):
        self.check_page_break(8)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(30, 30, 30)
        self.cell(55, 5, label.upper())
        self.set_font("Helvetica", "", 9)
        self.cell(0, 5, sanitize(value))
        self.ln(6)

    def check_page_break(self, h):
        if self.get_y() + h > self.h - 20:
            self.add_page()


def main():
    db = sqlite3.connect(DB_PATH)
    row = db.execute(
        "SELECT complete_result FROM analyses WHERE id=?", (ANALYSIS_ID,)
    ).fetchone()
    data = json.loads(row[0])
    fa = data["final_analysis"]

    pdf = OpNote()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_left_margin(18)
    pdf.set_right_margin(18)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 8, "OPERATIVE NOTE", align="C")
    pdf.ln(10)

    # Header fields
    pdf.field_short("Date of Procedure", "March 26, 2026")
    pdf.field_short("Surgeon", "[Attending Surgeon Name]")
    pdf.field_short("Assistant", "[Assistant Name]")
    pdf.field_short("Anesthesia", "General (not captured on video)")
    pdf.ln(2)
    pdf.field_short("Preoperative Diagnosis", "Diaphragmatic (hiatal) hernia (K44.9)")
    pdf.field_short("Postoperative Diagnosis", "Diaphragmatic (hiatal) hernia (K44.9)")
    pdf.field_short(
        "Procedure Performed",
        "Laparoscopic hiatal hernia repair with posterior cruroplasty and mesh reinforcement",
    )
    pdf.ln(2)

    # Findings
    pdf.field(
        "Findings",
        "Diagnostic laparoscopy revealed grossly normal upper abdominal anatomy "
        "without significant adhesions or acute inflammation. "
        "A diaphragmatic (hiatal) hernia was identified at the diaphragmatic hiatus. "
        "During the reconstructive phase, significant intraoperative hemorrhage and "
        "hematoma formation was encountered at the diaphragmatic hiatus, severely "
        "obscuring the operative field. The diaphragmatic crural tissue was noted to "
        "be inflamed and friable, contributing to the hemorrhage and complicating "
        "the sutured repair.",
    )

    # Description of procedure
    pdf.field(
        "Description of Procedure",
        "The patient was placed under general anesthesia and positioned for "
        "laparoscopic surgery. Pneumoperitoneum was established and trocars were "
        "placed. A diagnostic laparoscopy was performed, surveying the upper and "
        "mid-abdomen, which revealed grossly normal anatomy with no significant "
        "adhesions or inflammation. "
        "A Nathanson-style liver retractor was placed to elevate the left lobe of "
        "the liver, exposing the stomach and esophageal hiatus. "
        "Meticulous dissection of the distal esophagus and proximal stomach from "
        "the diaphragmatic crura was performed using a Harmonic 1100 ultrasonic "
        "dissector and laparoscopic graspers (KARL STORZ). The periesophageal "
        "fibrofatty and areolar attachments were systematically divided from the "
        "underlying crura. A retroesophageal window was created, and the esophagus "
        "was encircled with a Penrose drain for retraction. Full circumferential "
        "mobilization of the distal esophagus was achieved. "
        "A posterior cruroplasty was initiated using interrupted intracorporeal "
        "sutures with barbed suture material. An esophageal bougie was temporarily "
        "placed to gauge the tightness of the crural repair. Felt-like pledgets "
        "were applied to reinforce the crural suture line. The Penrose drain was "
        "subsequently removed upon completion of the dissection phase. "
        "At approximately 45 minutes into the procedure, a large hematoma was "
        "discovered at the diaphragmatic hiatus with significant persistent "
        "hemorrhage, severely obscuring the operative field. The crural tissue was "
        "noted to be inflamed and friable, complicating the repair. Despite these "
        "challenging hemorrhagic conditions, the cruroplasty was continued. "
        "A large surgical mesh was introduced and secured over the sutured crural "
        "repair for reinforcement using intracorporeal suturing. "
        "Multiple surgical clips were applied to hyperemic tissue at the "
        "diaphragmatic hiatus as a hemostatic measure. "
        "Near the conclusion of the recorded procedure, the video feed was lost, "
        "likely due to the laparoscopic camera being disconnected or removed from "
        "the operative field. Subsequent surgical activity, if any, was not captured.",
    )

    # Complications
    pdf.field(
        "Complications",
        "1. Significant intraoperative hemorrhage and hematoma formation at the "
        "diaphragmatic hiatus. "
        "2. Inflamed and friable diaphragmatic crural tissue. "
        "3. Obscured operative field and visualization due to bleeding. "
        "4. Temporary camera system technical malfunction. "
        "5. Hemostasis challenges requiring application of multiple surgical clips. "
        "No conversion to open surgery was required.",
    )

    # Short fields
    pdf.field_short("Estimated Blood Loss", "Significant, unquantified")
    pdf.field_short("Specimens", "None")
    pdf.field_short("Drains", "None documented on video")
    pdf.field_short("Disposition", "[To be completed by attending]")
    pdf.ln(2)

    # Instruments
    instruments = fa.get("instruments_detected", [])
    if instruments:
        pdf.field("Instruments", ", ".join(instruments))

    # Billing codes
    cpt = fa.get("cpt_codes", [])
    icd = fa.get("icd_codes", [])
    if cpt or icd:
        pdf.check_page_break(15)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 5, "SUGGESTED BILLING CODES")
        pdf.ln(6)

        for c in cpt:
            pdf.check_page_break(15)
            desc = c.get("description", "")
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(18)
            pdf.multi_cell(0, 5, sanitize(f"CPT {c['code']} - {desc}"), align="L")
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(110, 110, 110)
            pdf.set_x(18)
            pdf.multi_cell(0, 4, sanitize(c["justification"]), align="L")
            pdf.ln(3)

        for c in icd:
            pdf.check_page_break(15)
            desc = c.get("description", "")
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(18)
            pdf.multi_cell(0, 5, sanitize(f"ICD-10 {c['code']} - {desc}"), align="L")
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(110, 110, 110)
            pdf.set_x(18)
            pdf.multi_cell(0, 4, sanitize(c["justification"]), align="L")
            pdf.ln(3)

    # Signature block
    pdf.ln(10)
    pdf.check_page_break(20)
    pdf.set_draw_color(30, 30, 30)
    pdf.line(18, pdf.get_y(), 100, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 5, "Surgeon Signature / Date")

    pdf.output(OUT_PATH)
    print(f"Operative note generated: {OUT_PATH}")
    print(f"Pages: {pdf.page_no()}")


if __name__ == "__main__":
    main()
