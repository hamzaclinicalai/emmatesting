#!/usr/bin/env python3
"""Generate PDF report from analysis database."""
import sqlite3
import json
import sys

from fpdf import FPDF

ANALYSIS_ID = "2ff0c8e7-d877-4620-89e6-01ab953fe3a9"
DB_PATH = "C:/Users/mna27/AppData/Roaming/com.emma.general-surgery/emma.db"
OUT_PATH = "C:/Users/mna27/Downloads/emma-tauri/videos/surgical_video_report.pdf"


def sanitize(text):
    """Clean text for PDF: normalize whitespace and replace unicode with latin-1 safe chars."""
    import re
    t = str(text)
    # Replace unicode with ASCII equivalents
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
    # Normalize whitespace: collapse newlines and multiple spaces into single space
    t = re.sub(r"\s+", " ", t).strip()
    # Encode to latin-1, replacing anything else
    t = t.encode("latin-1", errors="replace").decode("latin-1")
    return t


class Report(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(30, 30, 30)
        self.cell(30, 8, "EMMA\xae", new_x="RIGHT")  # \xae = registered symbol
        self.set_font("Helvetica", "", 9)
        self.set_text_color(110, 110, 110)
        self.cell(80, 8, "Surgical Video Analysis Report", new_x="RIGHT")
        self.set_font("Helvetica", "B", 6.5)
        self.set_text_color(180, 40, 40)
        self.cell(0, 8, "AI GENERATED - MUST BE VERIFIED", align="R")
        self.ln(10)
        self.set_draw_color(200, 200, 200)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(3)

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
            "AI-Generated Report - Must be reviewed by a qualified healthcare professional",
            align="C",
        )
        self.set_x(170)
        self.cell(0, 5, f"{self.page_no()}/{{nb}}", align="R")

    def section_header(self, title):
        self.check_page_break(15)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 30, 30)
        self.cell(0, 6, title.upper())
        self.ln(6.5)
        self.set_draw_color(180, 180, 180)
        self.line(18, self.get_y(), 192, self.get_y())
        self.ln(3)

    def body_text(self, text):
        self.set_font("Helvetica", "", 9)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 4.5, sanitize(text), align="L")
        self.ln(2)

    def kv_row(self, label, value):
        self.check_page_break(10)
        val = sanitize(value)
        # Short values inline, long values stacked below
        if len(val) < 60:
            self.set_font("Helvetica", "B", 8.5)
            self.set_text_color(110, 110, 110)
            self.cell(42, 5, label)
            self.set_font("Helvetica", "", 8.5)
            self.set_text_color(30, 30, 30)
            self.cell(0, 5, val)
            self.ln(5.5)
        else:
            self.set_font("Helvetica", "B", 8.5)
            self.set_text_color(110, 110, 110)
            self.cell(0, 5, label)
            self.ln(5)
            self.set_font("Helvetica", "", 8.5)
            self.set_text_color(30, 30, 30)
            self.multi_cell(0, 4.5, val, align="L")
            self.ln(1.5)

    def bullet(self, text):
        self.check_page_break(10)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(30, 30, 30)
        self.cell(5, 4.5, "-")
        self.multi_cell(0, 4.5, sanitize(text), align="L")
        self.ln(0.5)

    def check_page_break(self, h):
        if self.get_y() + h > self.h - 20:
            self.add_page()

    def table_header(self, cols, widths):
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(60, 60, 60)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=True)
        self.ln()
        self.set_text_color(30, 30, 30)

    def table_row(self, cells, widths, alt=False):
        self.set_font("Helvetica", "", 7.5)
        if alt:
            self.set_fill_color(248, 248, 248)
        else:
            self.set_fill_color(255, 255, 255)

        # Calculate max height needed
        max_lines = 1
        for i, cell in enumerate(cells):
            lines = self.multi_cell(widths[i] - 1, 4, sanitize(cell), dry_run=True, output="LINES")
            max_lines = max(max_lines, len(lines))
        row_h = max(max_lines * 4 + 1, 6)

        self.check_page_break(row_h)
        y_start = self.get_y()
        x_start = self.get_x()

        for i, cell in enumerate(cells):
            x = x_start + sum(widths[:i])
            self.rect(x, y_start, widths[i], row_h, "DF" if alt else "D")
            self.set_xy(x + 0.5, y_start + 0.5)
            self.multi_cell(widths[i] - 1, 4, sanitize(cell), align="L")

        self.set_y(y_start + row_h)


def main():
    db = sqlite3.connect(DB_PATH)
    row = db.execute(
        "SELECT complete_result FROM analyses WHERE id=?", (ANALYSIS_ID,)
    ).fetchone()
    data = json.loads(row[0])
    fa = data["final_analysis"]

    pdf = Report()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_left_margin(18)
    pdf.set_right_margin(18)
    pdf.add_page()

    # Meta stats
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(30, 30, 30)
    stats = f"{len(fa['findings'])} findings   |   {len(fa['interventions'])} interventions   |   {len(fa['safety_flags'])} safety flags"
    pdf.cell(0, 5, stats)
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(110, 110, 110)
    pdf.cell(
        0,
        5,
        "Laparoscopic Hiatal Hernia Repair  |  Duration: 77 min  |  March 26, 2026",
    )
    pdf.ln(8)

    # 1. Procedure Summary
    pdf.section_header("Procedure Summary")
    pdf.body_text(fa["procedure_summary"])

    # 2. Safety Flags
    flags = fa.get("safety_flags", [])
    if flags:
        pdf.section_header(f"Safety Flags ({len(flags)})")
        widths = [24, 150]
        pdf.table_header(["Timestamp", "Flag"], widths)
        for i, s in enumerate(flags):
            pdf.table_row([s["timestamp"], s["flag"]], widths, alt=i % 2 == 1)
        pdf.ln(4)

    # 3. Findings
    findings = fa.get("findings", [])
    if findings:
        pdf.section_header("Findings")
        widths = [12, 30, 88, 20, 24]
        pdf.table_header(["ID", "Location", "Description", "Severity", "Time"], widths)
        for i, f in enumerate(findings):
            pdf.table_row(
                [
                    f.get("id", ""),
                    f.get("location", ""),
                    f.get("description", ""),
                    f.get("severity", "") or "",
                    f.get("timestamp", ""),
                ],
                widths,
                alt=i % 2 == 1,
            )
        pdf.ln(4)

    # 4. Interventions
    interventions = fa.get("interventions", [])
    if interventions:
        pdf.section_header("Interventions")
        widths = [12, 24, 72, 38, 28]
        pdf.table_header(["ID", "Technique", "Details", "Instruments", "Time"], widths)
        for i, intv in enumerate(interventions):
            instruments = (
                ", ".join(intv.get("instruments_used", []))
                if intv.get("instruments_used")
                else ""
            )
            ts = intv.get("timestamp_start", "")
            te = intv.get("timestamp_end", "")
            time_range = f"{ts} - {te}" if ts else ""
            pdf.table_row(
                [
                    intv.get("id", ""),
                    intv.get("technique", ""),
                    intv.get("details", ""),
                    instruments,
                    time_range,
                ],
                widths,
                alt=i % 2 == 1,
            )
        pdf.ln(4)

    # 5. Negative Findings
    neg = fa.get("negative_findings", [])
    if neg:
        pdf.section_header("Negative Findings")
        for nf in neg:
            pdf.bullet(nf)
        pdf.ln(3)

    # 6. Major Events
    events = fa.get("major_events", [])
    if events:
        pdf.section_header("Major Events")
        widths = [24, 150]
        pdf.table_header(["Timestamp", "Event"], widths)
        for i, e in enumerate(events):
            pdf.table_row(
                [e.get("timestamp", ""), e.get("description", "")],
                widths,
                alt=i % 2 == 1,
            )
        pdf.ln(4)

    # 7. Compartment Completeness
    cc = fa.get("compartment_completeness", {})
    if cc.get("areas_inspected"):
        pdf.section_header("Compartment Completeness")
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(110, 110, 110)
        pdf.cell(0, 5, "Inspected")
        pdf.ln(5)
        for area in cc["areas_inspected"]:
            pdf.bullet(area)
        not_insp = cc.get("areas_not_inspected", [])
        if not_insp:
            pdf.ln(1)
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(110, 110, 110)
            pdf.cell(0, 5, "Not Inspected")
            pdf.ln(5)
            for area in not_insp:
                pdf.bullet(area)
        ca = cc.get("completeness_assessment", "")
        if ca:
            pdf.ln(1)
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(110, 110, 110)
            pdf.cell(0, 5, "Assessment")
            pdf.ln(5)
            pdf.body_text(ca)
        pdf.ln(2)

    # 8. Standard of Care
    soc = fa.get("standard_of_care", {})
    if soc.get("steps_completed"):
        pdf.section_header("Standard of Care")
        for step in soc["steps_completed"]:
            pdf.bullet(step)
        not_doc = soc.get("steps_not_documented", [])
        if not_doc:
            pdf.ln(1)
            pdf.set_font("Helvetica", "B", 8)
            pdf.set_text_color(30, 30, 30)
            pdf.cell(0, 5, "Not Documented:")
            pdf.ln(5)
            for step in not_doc:
                pdf.bullet(step)
        assessment = soc.get("assessment", "")
        if assessment:
            pdf.ln(1)
            pdf.kv_row("Assessment", assessment)
        pdf.ln(3)

    # 9. Perioperative
    po = fa.get("perioperative", {})
    if po:
        pdf.section_header("Perioperative Data")
        ebl = po.get("estimated_blood_loss", "")
        if ebl:
            pdf.kv_row("Est. Blood Loss", ebl)
        comps = po.get("complications", [])
        if comps:
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_text_color(110, 110, 110)
            pdf.cell(0, 5, "Complications:")
            pdf.ln(5)
            for comp in comps:
                pdf.bullet(comp)
        dur = po.get("duration_assessment", "")
        if dur:
            pdf.kv_row("Duration", dur)
        pdf.ln(3)

    # 10. Procedure Timeline
    timeline = fa.get("timeline", [])
    if isinstance(timeline, list) and timeline:
        pdf.section_header("Procedure Timeline")
        widths = [22, 32, 120]
        pdf.table_header(["Time", "Phase", "Description"], widths)
        for i, entry in enumerate(timeline):
            pdf.table_row(
                [entry["timestamp"], entry["phase"], entry["description"]],
                widths,
                alt=i % 2 == 1,
            )
        pdf.ln(4)

    # 11. Equipment & Instruments
    equip = fa.get("equipment", {})
    instruments_list = fa.get("instruments_detected", [])
    if equip or instruments_list:
        pdf.section_header("Equipment & Instruments")
        if equip:
            for cat, items in equip.items():
                label = cat.replace("_", " ").title()
                if isinstance(items, list):
                    pdf.kv_row(label, ", ".join(items))
                else:
                    pdf.kv_row(label, str(items))
        if instruments_list:
            pdf.ln(1)
            pdf.kv_row("All Instruments", ", ".join(instruments_list))
        pdf.ln(3)

    # 12. Billing Codes
    cpt = fa.get("cpt_codes", [])
    icd = fa.get("icd_codes", [])
    if cpt or icd:
        pdf.section_header("Suggested Billing Codes")
        widths = [16, 16, 55, 87]
        pdf.table_header(["Type", "Code", "Description", "Justification"], widths)
        row_idx = 0
        for c in cpt:
            pdf.table_row(
                ["CPT", c["code"], c.get("description", ""), c["justification"]],
                widths,
                alt=row_idx % 2 == 1,
            )
            row_idx += 1
        for c in icd:
            pdf.table_row(
                ["ICD-10", c["code"], c.get("description", ""), c["justification"]],
                widths,
                alt=row_idx % 2 == 1,
            )
            row_idx += 1

    # 13. Tiered Analysis Results
    tier_configs = [
        ("Active Thinking (15s)", data.get("active_results", [])),
        ("Deep Thought (60s)", data.get("deep_results", [])),
        ("Short-Term Memory (5min)", data.get("short_results", [])),
        ("Long-Term Memory (15min)", data.get("long_results", [])),
    ]

    for tier_label, results in tier_configs:
        if not results:
            continue
        pdf.section_header(f"{tier_label} -- {len(results)} results")
        widths = [22, 25, 30, 97]
        pdf.table_header(["Window", "Location", "Activity", "Analysis"], widths)
        for i, r in enumerate(results):
            w = r.get("window", {})
            start = w.get("start_offset", 0)
            end = w.get("end_offset", 0)
            sm = int(start // 60)
            ss = int(start % 60)
            em = int(end // 60)
            es = int(end % 60)
            window_str = f"{sm}:{ss:02d} - {em}:{es:02d}"
            location = r.get("anatomical_location", "") or ""
            activity = r.get("primary_activity", "") or ""
            analysis = r.get("segment_analysis", "") or ""
            pdf.table_row(
                [window_str, location, activity, analysis],
                widths,
                alt=i % 2 == 1,
            )
        pdf.ln(4)

    pdf.output(OUT_PATH)
    print(f"PDF generated: {OUT_PATH}")
    print(f"Pages: {pdf.page_no()}")


if __name__ == "__main__":
    main()
