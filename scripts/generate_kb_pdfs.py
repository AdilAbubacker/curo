# ruff: noqa: E501
"""Generate the 4 synthetic Curo formal policy PDFs (with tables and page numbers).

Run via: uv run --with fpdf2 python scripts/generate_kb_pdfs.py
"""

from pathlib import Path

from fpdf import FPDF

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "knowledge_base"


class PolicyPDF(FPDF):
    def __init__(self, doc_title: str, doc_meta: str) -> None:
        super().__init__()
        self.doc_title = doc_title
        self.doc_meta = doc_meta
        self.set_auto_page_break(auto=True, margin=18)

    def header(self) -> None:
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(40, 70, 110)
        self.cell(
            0, 6, f"CURO HEALTH PVT. LTD.  |  {self.doc_title}", new_x="LMARGIN", new_y="NEXT"
        )
        self.set_font("Helvetica", "", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 5, self.doc_meta, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        self.set_draw_color(200, 210, 220)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(
            0, 8, f"Curo Pharmacy Policy Document  -  Page {self.page_no()}/{{nb}}", align="C"
        )

    def heading(self, text: str) -> None:
        self.ln(3)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(25, 45, 75)
        self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body(self, text: str) -> None:
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text: str) -> None:
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.set_x(14)
        self.multi_cell(0, 5.5, f"- {text}")

    def add_table(self, headers: list[str], rows: list[list[str]], col_widths: list[int]) -> None:
        self.ln(2)
        with self.table(
            col_widths=tuple(col_widths),
            text_align="LEFT",
            line_height=5.5,
            padding=2,
        ) as table:
            hdr = table.row()
            self.set_font("Helvetica", "B", 9)
            self.set_fill_color(230, 238, 248)
            for h in headers:
                hdr.cell(h)
            self.set_font("Helvetica", "", 9)
            for idx, r in enumerate(rows):
                row = table.row()
                if idx % 2 == 1:
                    self.set_fill_color(248, 250, 252)
                else:
                    self.set_fill_color(255, 255, 255)
                for cell in r:
                    row.cell(cell)
        self.ln(4)


def build_return_refund_pdf() -> None:
    pdf = PolicyPDF(
        "Return & Refund Policy",
        "Document ID: POL-RET-001 | Version: 1.2 | Effective Date: January 10, 2024 | Audience: Customer",
    )
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.heading("1. Overview & Standard Return Window")
    pdf.body(
        "Curo Health Pvt. Ltd. strives to ensure every medicine and healthcare product reaches you "
        "in safe, sealed, and verified condition. Under this policy (Version 1.2, effective January 10, 2024), "
        "eligible unopened medicines may be returned within 7 days from the date of delivery, provided the "
        "original packaging, intact tamper seal, batch number, expiry label, and tax invoice are preserved."
    )

    pdf.heading("2. Return Eligibility Matrix")
    pdf.add_table(
        ["Category", "Returnable?", "Window", "Conditions & Pickup Fee"],
        [
            [
                "Unopened OTC & Schedule H/H1 tablets/capsules (sealed strip/box)",
                "Yes",
                "7 days from delivery",
                "Intact seal, batch & invoice required. Rs. 49 pickup fee for change-of-mind (waived for CuroPlus).",
            ],
            [
                "Opened or partially used medicine strips / unsealed bottles",
                "No*",
                "N/A",
                "*Exception: eligible ONLY if damaged/leaked/wrong item reported within 24 hours with unboxing photos.",
            ],
            [
                "Cold-chain products (insulin, vaccines, biologics, 2-8 deg C)",
                "No*",
                "N/A",
                "Strict cold-chain safety. Only refundable if delivered warm/damaged and reported within 24 hours.",
            ],
            [
                "Healthcare devices (glucometers, BP monitors, nebulizers)",
                "Yes (unopened)",
                "7 days from delivery",
                "Unopened seal only. Defective devices after unboxing are covered under manufacturer warranty.",
            ],
            [
                "Surgical disposables, syringes, test strips, baby nutrition",
                "No*",
                "N/A",
                "Non-returnable for hygiene reasons unless wrong/expired/damaged on arrival (report within 24 hours).",
            ],
        ],
        [48, 24, 30, 88],
    )

    pdf.add_page()
    pdf.heading("3. Fine-Print Exceptions: Transit Damage, Wrong Item, or Near-Expiry")
    pdf.body(
        "Even for categories marked Non-Returnable (such as opened strips discovered defective during unboxing, "
        "cold-chain deliveries arriving with melted gel packs, or surgical disposables), Curo provides a 100% "
        "refund or free priority replacement when ALL of the following are met:"
    )
    pdf.bullet(
        "Reported within 24 hours of delivery timestamp via app, WhatsApp, or phone support."
    )
    pdf.bullet(
        "Customer uploads clear photos showing the shipping label, batch/expiry code, and visible defect."
    )
    pdf.bullet(
        "For near-expiry claims: medicine arrived with less than 3 months remaining shelf life (or expired)."
    )
    pdf.ln(2)
    pdf.body("No pickup fee is ever charged for damaged, expired, or wrong-item returns.")

    pdf.heading("4. Refund Timelines & Methods")
    pdf.add_table(
        ["Original Payment Method", "Refund Destination", "Processing Timeline"],
        [
            [
                "UPI (GPay, PhonePe, Paytm)",
                "Original UPI / Bank Account",
                "2 to 3 business days after pickup QC",
            ],
            [
                "Credit / Debit Card / Net Banking",
                "Original Card / Bank",
                "5 to 7 business days after pickup QC",
            ],
            [
                "Cash on Delivery (COD)",
                "Curo Wallet (withdrawable) or UPI",
                "Instant to Curo Wallet; 2-3 days via UPI",
            ],
            [
                "Any Payment Method (Optional)",
                "Curo Wallet Refund Balance",
                "Instant upon pickup verification (never expires)",
            ],
        ],
        [55, 65, 70],
    )

    pdf.heading("5. Quality Inspection & High-Value Refunds")
    pdf.body(
        "Returned parcels undergo pharmacist quality verification at our fulfilment hub within 48 hours of pickup. "
        "Refunds up to Rs. 2,000 can be approved automatically once quality check passes. Refunds exceeding Rs. 2,000 "
        "undergo secondary finance supervisor review, adding up to 1 business day."
    )

    pdf.output(str(OUT_DIR / "return_refund_policy.pdf"))


def build_prescription_pdf() -> None:
    pdf = PolicyPDF(
        "Prescription & Drug Schedule Compliance Policy",
        "Document ID: POL-RX-002 | Version: 2.0 | Effective Date: February 1, 2025 | Audience: Customer & Pharmacist",
    )
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.heading("1. Regulatory Compliance")
    pdf.body(
        "Curo operates in strict compliance with India's Drugs and Cosmetics Act, 1940 and the Drugs and "
        "Cosmetics Rules, 1945 (CDSCO guidelines). Every prescription-only order is reviewed by a registered "
        "Indian pharmacist before dispensing. Customer support agents cannot override pharmacist decisions."
    )

    pdf.heading("2. Drug Schedule Classification Table")
    pdf.add_table(
        ["Drug Schedule", "Examples", "Prescription Required?", "Sold on Curo? & Special Rules"],
        [
            [
                "OTC (Over-the-Counter)",
                "Paracetamol 500mg, ORS, antacids, multivitamins",
                "No",
                "Yes. Standard cart checkout with no prescription needed.",
            ],
            [
                "Schedule H",
                "Telmisartan (Telma 40), Metformin, Atorvastatin, Amlodipine",
                "Yes (Mandatory)",
                "Yes. Valid Rx required (valid 6 months for chronic care, 30 days for acute). Free Curo Doctor Consult available if missing.",
            ],
            [
                "Schedule H1",
                "Cefixime, Azithromycin, Alprazolam, Zolpidem, anti-TB drugs",
                "Yes (Strict)",
                "Yes (strict subset). Fresh Rx (< 30 days), doctor NMC reg no. mandatory, no auto-refills, logged in 3-year H1 register.",
            ],
            [
                "Schedule X",
                "Narcotics, strong psychotropics (e.g., Ketamine, Methylphenidate)",
                "Strict Narcotic Rx",
                "NO - STRICTLY PROHIBITED ONLINE. Curo never stocks, dispenses, or accepts orders for Schedule X drugs.",
            ],
        ],
        [34, 48, 30, 78],
    )

    pdf.add_page()
    pdf.heading("3. Mandatory Elements of a Valid Prescription")
    pdf.body(
        "To pass pharmacist verification, an uploaded prescription image or PDF must clearly display all 6 items:"
    )
    pdf.bullet(
        "Doctor's full name, clinic/hospital details, and valid NMC / State Medical Council registration number."
    )
    pdf.bullet(
        "Doctor's physical or compliant digital signature (and clinic stamp where applicable)."
    )
    pdf.bullet(
        "Patient's full name (must match the account holder or a registered family member profile)."
    )
    pdf.bullet(
        "Date of issue: within 6 months for chronic conditions, or within 30 days for acute / Schedule H1 medicines."
    )
    pdf.bullet(
        "Legible medicine name (brand or generic salt), strength (mg/ml), dosage frequency, and duration."
    )
    pdf.bullet("Clear, uncropped photograph without glare or obscured text.")

    pdf.heading("4. Prescription Rejection & Hold Workflow")
    pdf.body(
        "If a prescription fails verification, the order enters `Rx Rejected` status and an automated WhatsApp + SMS "
        "notification explains the exact reason along with a one-tap re-upload link. Orders remain on hold for 48 hours. "
        "If no valid prescription is uploaded within 48 hours (and the customer does not opt for a free Curo Doctor "
        "Consult for eligible Schedule H drugs), the order is automatically cancelled with a 100% refund."
    )

    pdf.output(str(OUT_DIR / "prescription_compliance_policy.pdf"))


def build_shipping_pdf() -> None:
    pdf = PolicyPDF(
        "Shipping Zones & Delivery Rate Card",
        "Document ID: POL-SHIP-003 | Version: 3.1 | Effective Date: February 1, 2025 | Audience: Customer",
    )
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.heading("1. Serviceable Network")
    pdf.body(
        "Curo delivers across 19,000+ Indian pincodes grouped into three service tiers. Delivery timelines are "
        "measured from the moment pharmacist verification completes (for Rx orders) or order confirmation (for OTC)."
    )

    pdf.heading("2. Standard Delivery Charges & ETA Rate Card")
    pdf.add_table(
        ["City Tier", "Order < Rs. 299", "Order Rs. 299 - 598", "Order >= Rs. 599", "Standard ETA"],
        [
            [
                "Tier-1 Metros (Mumbai, Delhi NCR, Bengaluru, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad)",
                "Rs. 59",
                "Rs. 39",
                "FREE",
                "1 - 2 business days",
            ],
            [
                "Tier-2 Cities (Jaipur, Kochi, Chandigarh, Indore, Lucknow, Coimbatore, Surat, Nagpur, etc.)",
                "Rs. 69",
                "Rs. 49",
                "FREE",
                "2 - 4 business days",
            ],
            [
                "Tier-3 Towns & Remote Pincodes",
                "Rs. 89",
                "Rs. 69",
                "Rs. 39 (FREE >= Rs. 799)",
                "4 - 7 business days",
            ],
        ],
        [62, 28, 34, 34, 32],
    )

    pdf.add_page()
    pdf.heading("3. Express, Cold-Chain, and CuroPlus Surcharges")
    pdf.add_table(
        ["Service Add-On", "Availability", "Fee", "Key Notes"],
        [
            [
                "Express 4-Hour Delivery",
                "Selected Tier-1 Metro pincodes (8 AM - 8 PM)",
                "Rs. 99 flat",
                "Prepaid only. Subject to local hub stock and pharmacist verification within 30 mins.",
            ],
            [
                "Cold-Chain Gel-Pack Delivery (2-8 deg C)",
                "45 major Indian cities",
                "Rs. 69 packaging fee",
                "Mandatory for insulin, vaccines, and biologics. Prepaid only; waived on cold-chain orders >= Rs. 1,500.",
            ],
            [
                "CuroPlus Member Standard Shipping",
                "All serviceable pincodes",
                "FREE on orders >= Rs. 199",
                "Also waives the Rs. 25 COD handling fee. Does not waive Express Rs. 99 or Cold-Chain Rs. 69 fee.",
            ],
        ],
        [44, 44, 36, 66],
    )

    pdf.heading("4. Delivery Delays & Repeat-Delay Compensation")
    pdf.body(
        "If a shipment crosses its estimated delivery date by more than 24 hours, Curo proactively alerts you on "
        "WhatsApp and escalates with the courier hub. If a customer experiences delivery delays on 2 or more orders "
        "within any rolling 60-day period, Curo credits Rs. 200 Goodwill Credit to their Curo Wallet (100% redeemable "
        "on future orders with no subtotal cap)."
    )

    pdf.output(str(OUT_DIR / "shipping_delivery_rate_card.pdf"))


def build_substitutes_pdf() -> None:
    pdf = PolicyPDF(
        "Generic Substitutes & Salt-Matching Guide",
        "Document ID: GUIDE-SUB-004 | Version: 1.4 | Effective Date: January 20, 2025 | Audience: Customer & Support",
    )
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.heading("1. How Curo Generic Substitutes Work")
    pdf.body(
        "In India, many popular branded medicines contain the exact same active pharmaceutical ingredient (salt) "
        "as lower-cost branded generics manufactured by WHO-GMP certified pharma companies. Switching to an "
        "equivalent generic can reduce chronic monthly medicine bills by 30% to 70%."
    )

    pdf.heading("2. Strict 3-Point Exact Match Rule")
    pdf.body(
        "Curo ONLY recommends a substitute when ALL THREE clinical attributes match 100% identically in our "
        "structured pharmacy catalog:"
    )
    pdf.bullet(
        "1. Exact Active Salt Composition (every active ingredient must match - no missing or extra salts)."
    )
    pdf.bullet(
        "2. Exact Strength / Dosage (e.g., Telma 40 [Telmisartan 40mg] can NEVER be substituted with Telma 80 [Telmisartan 80mg])."
    )
    pdf.bullet(
        "3. Exact Dosage Form & Release Profile (e.g., Sustained-Release / SR / XR / ER tablets are NEVER swapped with immediate-release tablets, syrups, or capsules)."
    )
    pdf.ln(2)
    pdf.body(
        "Disclaimer: Curo never swaps a medicine without explicit customer consent, and every substitute suggestion "
        "carries the mandatory advice: 'Please confirm this brand switch with your prescribing doctor.'"
    )

    pdf.add_page()
    pdf.heading("3. Illustrative Branded vs Generic Savings Table")
    pdf.add_table(
        [
            "Branded Medicine",
            "Active Salt & Strength",
            "Typical Brand MRP",
            "Curo Generic Est. Price",
            "Est. Savings",
        ],
        [
            ["Dolo 650 (15 tabs)", "Paracetamol 650mg Tablet", "Rs. 34", "Rs. 16", "~53%"],
            ["Telma 40 (15 tabs)", "Telmisartan 40mg Tablet", "Rs. 224", "Rs. 88", "~61%"],
            ["Pan 40 (15 tabs)", "Pantoprazole 40mg Tablet", "Rs. 165", "Rs. 62", "~62%"],
            [
                "Augmentin 625 Duo (10 tabs)",
                "Amoxycillin 500mg + Clavulanic Acid 125mg",
                "Rs. 223",
                "Rs. 118",
                "~47%",
            ],
            [
                "Glycomet-GP 1 (15 tabs)",
                "Glimepiride 1mg + Metformin 500mg SR",
                "Rs. 142",
                "Rs. 68",
                "~52%",
            ],
        ],
        [44, 58, 30, 34, 24],
    )

    pdf.heading("4. Non-Substitutable Medicines (Narrow Therapeutic Index - NTI)")
    pdf.body(
        "For Narrow Therapeutic Index (NTI) drugs, tiny differences in blood absorption between brands can affect "
        "clinical safety. Curo's catalog flags NTI medicines as NON-SUBSTITUTABLE unless a doctor specifically "
        "writes the alternate brand on a fresh prescription:"
    )
    pdf.bullet("Warfarin and Acenocoumarol (blood thinners / anticoagulants)")
    pdf.bullet("Levothyroxine (thyroid hormone replacement - e.g., Thyronorm, Eltroxin)")
    pdf.bullet("Phenytoin, Carbamazepine, and Sodium Valproate (anti-epileptics)")
    pdf.bullet("Lithium (mood stabilizer) and Digoxin (cardiac glycoside)")
    pdf.bullet("Immunosuppressants (Tacrolimus, Cyclosporine)")

    pdf.output(str(OUT_DIR / "generic_substitutes_guide.pdf"))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_return_refund_pdf()
    build_prescription_pdf()
    build_shipping_pdf()
    build_substitutes_pdf()
    print(f"Generated 4 PDFs in {OUT_DIR}")


if __name__ == "__main__":
    main()
