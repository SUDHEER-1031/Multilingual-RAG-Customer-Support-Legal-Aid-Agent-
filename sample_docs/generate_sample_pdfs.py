"""
Generate starter reference PDF documents for NyayaMitra AI local development and RAG evaluation.

NOTE: These generated PDFs are structured starter reference documents modeled on publicly
available Indian government scheme & statutory frameworks. For production use, always upload
official downloaded PDFs from india.gov.in, myscheme.gov.in, pmkisan.gov.in, or nalsa.gov.in.
"""

from pathlib import Path
import pymupdf


SAMPLE_DOCS = [
    {
        "filename": "pm_kisan_farmer_welfare_reference.pdf",
        "pages": [
            (
                "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) - Scheme Reference Guide\n"
                "Ministry of Agriculture & Farmers Welfare | Jurisdiction: Central\n"
                "Official Portal: https://pmkisan.gov.in | Reference Date: 2025-02-01\n\n"
                "1. Scheme Overview\n"
                "PM-KISAN is a Central Sector Scheme providing direct income support to all landholding "
                "farmer families across India to supplement their financial needs for agricultural inputs "
                "and domestic expenses.\n\n"
                "2. Financial Benefit\n"
                "Under the scheme, eligible landholding farmer families receive financial support of "
                "Rs. 6,000 per year, transferred directly into Aadhaar-seeded bank accounts via Direct "
                "Benefit Transfer (DBT) in three equal four-monthly installments of Rs. 2,000 each.\n\n"
                "3. Primary Eligibility Criteria\n"
                "- The applicant must belong to a landholding farmer family (husband, wife, and minor children) "
                "whose cultivable land is recorded in the State or Union Territory land records.\n"
                "- Mandatory e-KYC completion and Aadhaar-seeded active bank account are required for installment release.\n"
                "- Institutional landholders, serving or retired government officers/employees (except Class IV/Multi-Tasking Staff), "
                "income tax payers in the last assessment year, and constitutional post holders are excluded."
            ),
            (
                "4. Required Documents and Application Procedure\n"
                "Page 2 - PM-KISAN Operational Guidelines\n\n"
                "Required Documents Checklist:\n"
                "Document | Purpose | Verification Note\n"
                "Aadhaar Card | Identity and e-KYC | Mandatory for DBT verification\n"
                "Land Ownership Record (RoR / Khata / Pattadar Passbook) | Cultivable Land Proof | Must match State revenue records\n"
                "Bank Passbook / IFSC Details | Direct Benefit Transfer | Must be Aadhaar-linked (NPCI mapped)\n"
                "Mobile Number | OTP e-KYC & Status Alerts | Used on pmkisan.gov.in portal\n\n"
                "Application Steps:\n"
                "Step 1: Visit the official PM-KISAN portal (https://pmkisan.gov.in) and select 'New Farmer Registration' "
                "or approach the nearest Common Service Centre (CSC) / State Nodal Revenue Officer.\n"
                "Step 2: Enter Aadhaar number, mobile number, State/District details, and land parcel survey details.\n"
                "Step 3: Complete biometric or OTP-based e-KYC and verify land records with the local Patwari/VRO.\n"
                "Step 4: Track beneficiary status using registration number or Aadhaar on the official portal."
            ),
        ],
    },
    {
        "filename": "nalsa_free_legal_aid_handbook.pdf",
        "pages": [
            (
                "NALSA Free Legal Aid & Citizen Legal Rights Reference\n"
                "National Legal Services Authority (NALSA) | Jurisdiction: Central\n"
                "Statutory Basis: Legal Services Authorities Act, 1987 | Portal: https://nalsa.gov.in\n"
                "Toll-Free Legal Aid Helpline: 15100 | Reference Date: 2025-01-15\n\n"
                "1. Right to Free Legal Aid (Article 39A & Section 12)\n"
                "Under Article 39A of the Constitution of India and Section 12 of the Legal Services Authorities Act, 1987, "
                "eligible citizens are entitled to free and competent legal services without paying court fees, advocate fees, "
                "or process charges.\n\n"
                "2. Categories Eligible Under Section 12 of the Act\n"
                "- Any woman or child (regardless of income ceiling).\n"
                "- Members of a Scheduled Caste (SC) or Scheduled Tribe (ST).\n"
                "- Victims of human trafficking or beggars as referred under Article 23 of the Constitution.\n"
                "- Persons with disabilities as defined under statutory disability law.\n"
                "- Industrial workmen and victims of mass disaster, ethnic violence, caste atrocity, flood, drought, or earthquake.\n"
                "- Persons in custody (including protective homes or psychiatric hospitals).\n"
                "- Any citizen whose annual income does not exceed the prescribed threshold set by the respective State Government "
                "(commonly Rs. 1,00,000 to Rs. 3,00,000 depending on State rules; verify with your SLSA/DLSA)."
            ),
            (
                "3. How to Apply for Free Legal Aid & Lok Adalat Services\n"
                "Page 2 - NALSA Procedural Guide\n\n"
                "Service Channel | Authority Level | Portal / Helpline\n"
                "NALSA Portal & Helpline | National Level | https://nalsa.gov.in | Helpline: 15100\n"
                "State Legal Services Authority (SLSA) | State High Court & State Level | Respective State SLSA Office\n"
                "District Legal Services Authority (DLSA) | District & Subordinate Courts | District Court Complex Legal Aid Clinic\n"
                "Taluk Legal Services Committee (TLSC) | Taluk / Mandal Courts | Taluk Court Legal Services Front Office\n\n"
                "Application Steps:\n"
                "Step 1: Submit a simple written or online application at https://nalsa.gov.in or visit the nearest DLSA Front Office.\n"
                "Step 2: Attach identity proof and relevant eligibility proof (e.g., caste certificate, income affidavit, or category proof).\n"
                "Step 3: The Legal Services Committee verifies eligibility (typically within days, and urgently in custody/bail matters) "
                "and assigns an empaneled Legal Aid Counsel free of charge.\n"
                "Disclaimer: General statutory information only; contact a qualified advocate or DLSA for case-specific advice."
            ),
        ],
    },
    {
        "filename": "rti_and_consumer_rights_guide.pdf",
        "pages": [
            (
                "Right to Information (RTI) Act 2005 & Consumer Protection Act 2019 Citizen Guide\n"
                "Jurisdiction: Central | Reference Date: 2024-11-10\n"
                "Portals: https://rtionline.gov.in | https://edaakhil.nic.in | Consumer Helpline: 1915\n\n"
                "1. Filing an RTI Application (Sections 6 & 7 of RTI Act, 2005)\n"
                "- Any citizen of India may request information from a Public Authority by applying in writing or electronically "
                "in English, Hindi, or the official language of the area to the Public Information Officer (PIO).\n"
                "- Standard application fee for Central Government departments is Rs. 10; Below Poverty Line (BPL) applicants are exempt "
                "from fee upon submitting valid BPL proof.\n"
                "- Response Timeline (Section 7): The PIO must provide the information or reject with reasons within 30 days. "
                "If the information concerns the life or liberty of a person, it must be provided within 48 hours.\n"
                "- First Appeal (Section 19): If no reply is received within 30 days or the citizen is aggrieved, a First Appeal "
                "may be filed within 30 days before the First Appellate Authority (FAA) without additional fee for Central departments."
            ),
            (
                "2. Consumer Grievance & e-Daakhil Filing (Consumer Protection Act, 2019)\n"
                "Page 2 - Consumer Commissions & Pecuniary Jurisdiction\n\n"
                "Commission Tier | Pecuniary Jurisdiction (Value of Goods/Services Paid)\n"
                "District Consumer Commission | Up to Rs. 50 Lakh\n"
                "State Consumer Commission | Above Rs. 50 Lakh up to Rs. 2 Crore\n"
                "National Consumer Commission (NCDRC) | Above Rs. 2 Crore\n\n"
                "Steps to File Consumer Complaint:\n"
                "Step 1: Attempt resolution via the seller/service provider or call National Consumer Helpline (1915).\n"
                "Step 2: Register on https://edaakhil.nic.in and upload purchase invoices, warranty cards, and written complaint.\n"
                "Step 3: Complaints should generally be filed within 2 years from the date the cause of action arose."
            ),
        ],
    },
]


def _draw_wrapped_lines(page: pymupdf.Page, text: str, x: float = 48, y: float = 54, max_width: float = 500) -> None:
    lines = text.splitlines()
    cursor_y = y
    for line in lines:
        if " | " in line and not line.startswith("Official"):
            # Render pipe-delimited table rows inside simple bordered cells so PDFPlumber extracts them reliably
            cells = [c.strip() for c in line.split("|")]
            col_w = max_width / max(len(cells), 1)
            row_h = 24
            for i, cell in enumerate(cells):
                rect = pymupdf.Rect(x + i * col_w, cursor_y, x + (i + 1) * col_w, cursor_y + row_h)
                page.draw_rect(rect, color=(0.3, 0.3, 0.3), width=0.6)
                page.insert_textbox(
                    pymupdf.Rect(rect.x0 + 4, rect.y0 + 3, rect.x1 - 4, rect.y1 - 2),
                    cell,
                    fontsize=8.5,
                    fontname="helv",
                )
            cursor_y += row_h
            continue

        rect = pymupdf.Rect(x, cursor_y, x + max_width, cursor_y + 42)
        used = page.insert_textbox(rect, line, fontsize=10.5, fontname="helv")
        # Estimate vertical height consumed
        approx_lines = max(1, (len(line) // 82) + 1)
        cursor_y += approx_lines * 14 + 4
        if used < 0:
            cursor_y += 14


def generate_all(output_dir: Path | None = None) -> list[Path]:
    target_dir = output_dir or Path(__file__).resolve().parent
    target_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    for spec in SAMPLE_DOCS:
        doc = pymupdf.open()
        for page_text in spec["pages"]:
            page = doc.new_page(width=595, height=842)  # A4
            _draw_wrapped_lines(page, page_text)
        out_path = target_dir / spec["filename"]
        doc.save(out_path)
        doc.close()
        generated.append(out_path)
    return generated


if __name__ == "__main__":
    paths = generate_all()
    for p in paths:
        print(f"Generated: {p}")
