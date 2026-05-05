"""
Generate a sample hospital policy PDF for testing.
Run this script once to create a test document in data/pdfs/.
"""

from pathlib import Path

try:
    from fpdf import FPDF
except ImportError:
    print("Installing fpdf2...")
    import subprocess
    subprocess.check_call(["pip", "install", "fpdf2"])
    from fpdf import FPDF


def create_sample_pdf():
    """Create a realistic sample hospital policy PDF."""
    output_dir = Path("./data/pdfs")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "hospital_policy_manual.pdf"

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # --- Page 1: Leave Policy ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 15, "Hospital Policy Manual", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 10, "Effective Date: January 1, 2025", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)

    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "1. Leave Policy", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "All full-time employees are entitled to 20 days of paid annual leave per calendar year. "
        "Leave must be requested at least 14 days in advance through the HR portal. "
        "Emergency leave of up to 5 days may be granted without prior notice, subject to department "
        "head approval. Unused leave can be carried over to the next year, up to a maximum of 10 days. "
        "Part-time employees receive leave on a pro-rata basis.\n\n"
        "Sick leave is provided at 12 days per year. A medical certificate is required for absences "
        "exceeding 2 consecutive days. Maternity leave is granted for 26 weeks as per government "
        "regulations. Paternity leave is available for 2 weeks."
    ))
    pdf.ln(5)

    # --- Page 1 continued: Emergency Procedures ---
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "2. Emergency Procedures", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "In case of a fire emergency, all staff must follow the RACE protocol:\n"
        "- Rescue: Remove patients and visitors from immediate danger.\n"
        "- Alarm: Activate the nearest fire alarm pull station and call extension 5555.\n"
        "- Contain: Close all doors and windows to contain the fire.\n"
        "- Extinguish/Evacuate: Use a fire extinguisher if safe, or evacuate the area.\n\n"
        "Evacuation routes are posted on every floor. Assembly points are located in Parking Lot A "
        "and the South Garden. Fire drills are conducted quarterly. All new employees must complete "
        "fire safety training within their first week."
    ))

    # --- Page 2: Staff Responsibilities ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "3. Staff Responsibilities", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "All hospital staff are expected to:\n"
        "- Maintain patient confidentiality at all times per HIPAA regulations.\n"
        "- Wear identification badges visibly while on hospital premises.\n"
        "- Report any safety hazards or incidents to the Safety Officer within 24 hours.\n"
        "- Attend mandatory training sessions as scheduled by the HR department.\n"
        "- Follow infection control protocols including hand hygiene and PPE usage.\n\n"
        "Nurses must complete a shift handover report before leaving duty. Doctors are required "
        "to document all patient interactions in the Electronic Health Record (EHR) system within "
        "4 hours of the encounter. Support staff must follow the cleaning and sanitation schedule "
        "posted in their assigned areas."
    ))
    pdf.ln(5)

    # --- Page 2 continued: Visitor Policy ---
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "4. Visitor Policy", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "Visiting hours are from 10:00 AM to 8:00 PM daily. Each patient may have a maximum of "
        "2 visitors at a time. Children under 12 must be accompanied by an adult at all times. "
        "Visitors must check in at the front desk and obtain a visitor badge.\n\n"
        "Special visiting arrangements may be made for patients in critical care by contacting "
        "the Nursing Supervisor. No visitors are permitted in the Operating Theater, Sterile "
        "Processing areas, or the Pharmacy. Visitors showing symptoms of infectious disease "
        "will be asked to postpone their visit."
    ))

    # --- Page 3: Data Privacy and Security ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "5. Data Privacy and Security", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "All patient data is classified as Protected Health Information (PHI) under HIPAA. "
        "Staff must never share login credentials or leave workstations unlocked. Patient records "
        "may only be accessed on a need-to-know basis related to direct patient care.\n\n"
        "Data breaches must be reported to the IT Security team within 1 hour of discovery. "
        "The hospital uses AES-256 encryption for all electronic records. Paper records must be "
        "stored in locked cabinets and shredded when no longer needed. Annual data privacy "
        "training is mandatory for all employees."
    ))
    pdf.ln(5)

    # --- Page 3 continued: Grievance Procedure ---
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "6. Grievance Procedure", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, (
        "Employees may file a formal grievance through the following process:\n"
        "Step 1: Submit a written complaint to the immediate supervisor within 5 business days.\n"
        "Step 2: If unresolved, escalate to the Department Head within 10 business days.\n"
        "Step 3: If still unresolved, submit to the Grievance Committee via the HR portal.\n"
        "Step 4: The Committee will conduct a hearing within 15 business days and issue a decision.\n\n"
        "All grievances are handled confidentially. Retaliation against an employee filing a "
        "grievance is strictly prohibited and grounds for disciplinary action."
    ))

    pdf.output(str(output_path))
    print(f"Sample PDF created: {output_path}")
    return output_path


if __name__ == "__main__":
    create_sample_pdf()
