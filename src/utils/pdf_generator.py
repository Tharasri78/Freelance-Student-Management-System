import os
import json
import time
from pathlib import Path
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

from .file_manager import (
    INSTITUTE_NAME, INSTITUTE_ADDRESS, INSTITUTE_PHONE,
    INSTITUTE_EMAIL, INSTITUTE_WEBSITE, INSTITUTE_TAGLINE
)

def _decode_doc_paths(raw) -> List[str]:
    """Decodes a file_path field (may be JSON, semicolons, or plain path) into a List[str]."""
    if isinstance(raw, (list, tuple)):
        return [str(p).strip() for p in raw if p and str(p).strip()]
    if not raw:
        return []
    raw = str(raw).strip()
    if raw.startswith("["):
        try:
            decoded = json.loads(raw)
            if isinstance(decoded, list):
                return [str(p).strip() for p in decoded if p and str(p).strip()]
        except (json.JSONDecodeError, ValueError):
            pass
    return [p.strip() for p in raw.split(";") if p.strip()]

def display_value(val: Any) -> str:
    """Returns 'NIL' if val is None, empty, or whitespace-only; otherwise str(val).strip()."""
    if val is None:
        return "NIL"
    s = str(val).strip()
    if not s or s.lower() in ("none", "null", "undefined", "nan"):
        return "NIL"
    return s

def format_currency(amount: Any) -> str:
    """Formats amount with Indian Rupee symbol ₹ cleanly. Legitimate 0 returns ₹ 0.00."""
    try:
        val = float(amount or 0.0)
    except (ValueError, TypeError):
        val = 0.0
    return f"₹ {val:,.2f}"

class PDFGenerator:
    def __init__(self, file_manager, db_manager):
        self.fm = file_manager
        self.db = db_manager

    def generate_student_master_record(self, student_id: str) -> str:
        """Generates a complete A4 PDF Student Application Form & Master Record matching official specs."""
        student = self.db.get_student_by_id(student_id)
        if not student:
            raise ValueError(f"Student {student_id} not found.")

        payments = self.db.get_fee_payments(student_id)
        placements = self.db.get_placements(student_id)
        hostel = self.db.get_hostel_record(student_id)
        review = self.db.get_course_review(student_id)
        docs = self.db.get_student_documents(student_id)

        self.fm.reports_dir.mkdir(parents=True, exist_ok=True)
        base_filename = f"Master_Record_{student_id.replace('-', '_')}"
        output_path = self.fm.reports_dir / f"{base_filename}.pdf"

        # Check write access: if existing file is locked by Adobe/Viewer, append timestamp
        if output_path.exists():
            try:
                with open(output_path, "a+"):
                    pass
            except (IOError, OSError, PermissionError):
                output_path = self.fm.reports_dir / f"{base_filename}_{int(time.time())}.pdf"

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=30,
            rightMargin=30,
            topMargin=30,
            bottomMargin=30
        )

        styles = getSampleStyleSheet()
        
        # Custom Styles
        title_style = ParagraphStyle(
            'HeaderTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=16,
            textColor=colors.HexColor('#1A365D'),
            alignment=1
        )
        
        sub_title_style = ParagraphStyle(
            'HeaderSub',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#2B6CB0'),
            alignment=1
        )

        hdr_address_style = ParagraphStyle(
            'HdrAddress',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8,
            leading=11,
            textColor=colors.HexColor('#4A5568')
        )

        section_title_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=11,
            textColor=colors.HexColor('#FFFFFF'),
            backColor=colors.HexColor('#1A365D'),
            borderPadding=(3, 6, 3, 6),
            spaceBefore=6,
            spaceAfter=4
        )

        label_style = ParagraphStyle(
            'LabelStyle',
            fontName='Helvetica-Bold',
            fontSize=8,
            leading=10,
            textColor=colors.HexColor('#2D3748')
        )

        val_style = ParagraphStyle(
            'ValStyle',
            fontName='Helvetica',
            fontSize=8,
            leading=10,
            textColor=colors.HexColor('#1A202C')
        )

        story = []

        # 1. Header — full-width navy strip so logo navy background blends naturally
        # Logo is 706x656 px → aspect ratio 1.076:1 (wider than tall)
        NAVY = colors.HexColor('#1A365D')
        NAVY_LIGHT = colors.HexColor('#2B6CB0')
        WHITE = colors.white
        LIGHT_BLUE = colors.HexColor('#BEE3F8')

        # Available width: A4(595pt) - leftMargin(30) - rightMargin(30) = 535pt ≈ 7.43 inch
        TOTAL_W = 7.43 * inch
        LOGO_H = 1.1 * inch
        LOGO_W = LOGO_H * (706 / 656)   # preserve exact 706×656 aspect ratio → 1.184 inch
        LOGO_COL_W = LOGO_W + 0.2 * inch  # cell width with small side padding
        TEXT_COL_W = TOTAL_W - LOGO_COL_W

        logo_img = None
        if os.path.exists(self.fm.logo_path):
            try:
                logo_img = Image(self.fm.logo_path, width=LOGO_W, height=LOGO_H)
                logo_img.hAlign = 'CENTER'
            except Exception:
                logo_img = None

        white_hdr_style = ParagraphStyle(
            'WhiteHdr',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=15,
            textColor=WHITE,
        )
        white_sub_style = ParagraphStyle(
            'WhiteSub',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8,
            leading=11,
            textColor=LIGHT_BLUE,
        )

        inst_name_p = Paragraph(INSTITUTE_NAME, white_hdr_style)
        inst_detail_p = Paragraph(
            f"{INSTITUTE_ADDRESS}<br/>"
            f"Phone: {INSTITUTE_PHONE} &nbsp;|&nbsp; Email: {INSTITUTE_EMAIL}<br/>"
            f"Website: {INSTITUTE_WEBSITE} &nbsp;|&nbsp; <i>{INSTITUTE_TAGLINE}</i>",
            white_sub_style
        )

        if logo_img:
            hdr_data = [[logo_img, [inst_name_p, Spacer(1, 3), inst_detail_p]]]
            hdr_cols = [LOGO_COL_W, TEXT_COL_W]
        else:
            hdr_data = [[[inst_name_p, Spacer(1, 3), inst_detail_p]]]
            hdr_cols = [TOTAL_W]

        header_table = Table(hdr_data, colWidths=hdr_cols)
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), NAVY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),
            ('ALIGN', (1, 0), (1, 0), 'LEFT'),
            ('LEFTPADDING', (0, 0), (0, 0), 4),
            ('RIGHTPADDING', (0, 0), (0, 0), 4),
            ('LEFTPADDING', (1, 0), (1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 4))

        # Title & Subtitle
        story.append(Paragraph("STUDENT APPLICATION FORM", title_style))
        story.append(Paragraph("STUDENT DETAILS & ENROLLMENT RECORD", sub_title_style))
        story.append(Spacer(1, 4))

        # SECTION 1: PERSONAL DETAILS
        story.append(Paragraph("1. PERSONAL DETAILS", section_title_style))
        
        photo_element = None
        if student.get("photo_path") and os.path.exists(student["photo_path"]):
            try:
                photo_element = Image(student["photo_path"], width=1.1*inch, height=1.3*inch)
            except Exception:
                photo_element = None

        if not photo_element:
            p_text = Paragraph("<font size=7 color='#718096'>No Photo<br/>Available</font>", ParagraphStyle('NoPhoto', parent=val_style, alignment=1))
            photo_element = Table([[p_text]], colWidths=[1.1*inch], rowHeights=[1.3*inch])
            photo_element.setStyle(TableStyle([
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F7FAFC')),
                ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E0')),
            ]))

        pers_data = [
            [Paragraph("Student ID:", label_style), Paragraph(display_value(student.get("student_id")), val_style),
             Paragraph("App No / Date:", label_style), Paragraph(f"{display_value(student.get('app_no'))} / {display_value(student.get('app_date'))}", val_style)],
            [Paragraph("Student Name:", label_style), Paragraph(display_value(student.get("name")), val_style),
             Paragraph("Batch No / Pref:", label_style), Paragraph(f"{display_value(student.get('batch_no'))} / {display_value(student.get('batch_preferred'))}", val_style)],
            [Paragraph("Father/Guardian:", label_style), Paragraph(display_value(student.get("father_name")), val_style),
             Paragraph("Sex / DOB:", label_style), Paragraph(f"{display_value(student.get('sex'))} / {display_value(student.get('dob'))}", val_style)],
            [Paragraph("Mobile / Email:", label_style), Paragraph(f"{display_value(student.get('mobile'))} | {display_value(student.get('email'))}", val_style),
             Paragraph("Education:", label_style), Paragraph(display_value(student.get("education")), val_style)],
            [Paragraph("Course Preferred:", label_style), Paragraph(display_value(student.get("course_preferred")), val_style),
             Paragraph("Branch:", label_style), Paragraph(display_value(student.get("branch_preferred")), val_style)],
            [Paragraph("Postal Address:", label_style), Paragraph(display_value(student.get("address")), val_style),
             Paragraph("Status:", label_style), Paragraph(display_value(student.get("status", "Active")), val_style)],
        ]
        
        info_table = Table(pers_data, colWidths=[1.0*inch, 2.0*inch, 1.0*inch, 1.8*inch])
        info_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#F7FAFC')),
            ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#F7FAFC')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))

        top_block = Table([[info_table, photo_element]], colWidths=[5.9*inch, 1.3*inch])
        top_block.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
        story.append(top_block)
        story.append(Spacer(1, 4))

        # SECTION 2: FEES DETAILS
        story.append(Paragraph("2. FEES DETAILS", section_title_style))
        total_fee = float(student.get("total_fee") or 0.0)
        total_paid = float(student.get("paid_amount") or 0.0)
        balance = float(student.get("balance_amount") or 0.0)

        fee_summary_data = [
            [Paragraph("Total Training Fees", label_style), Paragraph("Total Paid", label_style), Paragraph("BALANCE FEES", label_style)],
            [Paragraph(format_currency(total_fee), val_style), Paragraph(format_currency(total_paid), val_style), Paragraph(format_currency(balance), val_style)]
        ]
        fee_sum_table = Table(fee_summary_data, colWidths=[2.4*inch, 2.4*inch, 2.4*inch])
        fee_sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EBF8FF')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#BEE3F8')),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(fee_sum_table)
        story.append(Spacer(1, 3))

        # Itemized Payment History Table
        story.append(Paragraph("<b>Payment History</b>", label_style))
        pay_data = [[
            Paragraph("<b>S.No</b>", label_style), Paragraph("<b>Date</b>", label_style), Paragraph("<b>Month</b>", label_style),
            Paragraph("<b>Amount (₹)</b>", label_style), Paragraph("<b>Mode</b>", label_style),
            Paragraph("<b>Receipt No</b>", label_style), Paragraph("<b>Remarks</b>", label_style)
        ]]
        if payments:
            for idx, p in enumerate(payments, 1):
                pay_data.append([
                    Paragraph(str(idx), val_style),
                    Paragraph(display_value(p.get("payment_date")), val_style),
                    Paragraph(display_value(p.get("payment_month")), val_style),
                    Paragraph(format_currency(float(p.get("amount", 0.0))), val_style),
                    Paragraph(display_value(p.get("payment_mode")), val_style),
                    Paragraph(display_value(p.get("receipt_no")), val_style),
                    Paragraph(display_value(p.get("remarks")), val_style)
                ])
        else:
            pay_data.append([
                Paragraph("-", val_style), Paragraph("NIL", val_style), Paragraph("NIL", val_style),
                Paragraph("₹ 0.00", val_style), Paragraph("NIL", val_style), Paragraph("NIL", val_style), Paragraph("NIL", val_style)
            ])
        
        pay_table = Table(pay_data, colWidths=[0.5*inch, 1.0*inch, 1.0*inch, 1.1*inch, 0.9*inch, 1.0*inch, 1.7*inch])
        pay_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EDF2F7')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(pay_table)
        story.append(Spacer(1, 4))

        # SECTION 3: HOSTEL DETAILS
        story.append(Paragraph("3. HOSTEL DETAILS", section_title_style))
        h_req = display_value(hostel.get("hostel_required"))
        h_join = display_value(hostel.get("joining_date"))
        h_fee = format_currency(hostel.get("hostel_fee", 0.0))
        h_paid = format_currency(hostel.get("hostel_paid", 0.0))
        h_last = display_value(hostel.get("last_payment_date"))
        h_rem = display_value(hostel.get("remarks"))

        hostel_data = [
            [Paragraph("Hostel Required:", label_style), Paragraph(h_req, val_style),
             Paragraph("Joining Date:", label_style), Paragraph(h_join, val_style)],
            [Paragraph("Hostel Fee (₹):", label_style), Paragraph(h_fee, val_style),
             Paragraph("Hostel Paid (₹):", label_style), Paragraph(h_paid, val_style)],
            [Paragraph("Last Payment Date:", label_style), Paragraph(h_last, val_style),
             Paragraph("Remarks:", label_style), Paragraph(h_rem, val_style)]
        ]
        hostel_table = Table(hostel_data, colWidths=[1.3*inch, 2.3*inch, 1.3*inch, 2.3*inch])
        hostel_table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#F7FAFC')),
            ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#F7FAFC')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(hostel_table)
        story.append(Spacer(1, 4))

        # SECTION 4: DOCUMENTS
        story.append(Paragraph("4. DOCUMENTS", section_title_style))
        doc_types = [
            "Aadhaar",
            "Biodata",
            "Educational Certificate",
            "ID Proof",
            "Experience Certificate",
            "CNC Certificate",
            "Company Agreement 1",
            "Company Agreement 2",
            "Company Agreement 3",
            "Other Documents"
        ]
        doc_rows = [[Paragraph("<b>S.No</b>", label_style), Paragraph("<b>Document Type</b>", label_style), Paragraph("<b>File Status / Path</b>", label_style)]]
        for d_idx, d_name in enumerate(doc_types, 1):
            raw_val = docs.get(d_name) if docs else []
            f_list = _decode_doc_paths(raw_val)

            if not f_list:
                d_status = "NIL"
            elif len(f_list) == 1:
                fp = f_list[0]
                if os.path.exists(fp):
                    d_status = f"Uploaded: {os.path.basename(fp)}"
                else:
                    d_status = f"File Missing: {os.path.basename(fp)}"
            else:
                status_parts = ["<b>Uploaded:</b>"]
                for i, fp in enumerate(f_list, 1):
                    fn = os.path.basename(fp)
                    if os.path.exists(fp):
                        status_parts.append(f"{i}. {fn}")
                    else:
                        status_parts.append(f"{i}. {fn} (Missing)")
                d_status = "<br/>".join(status_parts)

            doc_rows.append([
                Paragraph(str(d_idx), val_style),
                Paragraph(d_name, val_style),
                Paragraph(d_status, val_style)
            ])
        doc_table = Table(doc_rows, colWidths=[0.6*inch, 3.2*inch, 3.4*inch])
        doc_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EDF2F7')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(doc_table)
        story.append(Spacer(1, 4))

        # SECTION 5: TRAINING CERTIFICATE DETAILS
        story.append(Paragraph("5. TRAINING CERTIFICATE DETAILS", section_title_style))
        cert_raw = student.get("cert_copy_path") or ""
        cert_list = _decode_doc_paths(cert_raw)

        if not cert_list:
            cert_copy_status = "NIL"
        elif len(cert_list) == 1:
            cp = cert_list[0]
            if os.path.exists(cp):
                cert_copy_status = f"Uploaded: {os.path.basename(cp)}"
            else:
                cert_copy_status = f"File Missing: {os.path.basename(cp)}"
        else:
            c_parts = ["<b>Uploaded:</b>"]
            for i, cp in enumerate(cert_list, 1):
                fn = os.path.basename(cp)
                if os.path.exists(cp):
                    c_parts.append(f"{i}. {fn}")
                else:
                    c_parts.append(f"{i}. {fn} (Missing)")
            cert_copy_status = "<br/>".join(c_parts)

        cert_data = [
            [Paragraph("Course Start Date:", label_style), Paragraph(display_value(student.get("course_start_date")), val_style),
             Paragraph("Course Completion Date:", label_style), Paragraph(display_value(student.get("course_end_date")), val_style)],
            [Paragraph("Certificate Issued:", label_style), Paragraph(display_value(student.get("cert_issued", "No")), val_style),
             Paragraph("Issue Date:", label_style), Paragraph(display_value(student.get("cert_date")), val_style)],
            [Paragraph("Certificate Number:", label_style), Paragraph(display_value(student.get("cert_no")), val_style),
             Paragraph("Certificate Copy:", label_style), Paragraph(cert_copy_status, val_style)]
        ]
        cert_table = Table(cert_data, colWidths=[1.3*inch, 2.3*inch, 1.3*inch, 2.3*inch])
        cert_table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#F7FAFC')),
            ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#F7FAFC')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(cert_table)
        story.append(Spacer(1, 4))

        # SECTION 6: COURSE REVIEW
        story.append(Paragraph("6. COURSE REVIEW", section_title_style))
        rv_posted = display_value(review.get("review_posted", "No"))
        rv_date = display_value(review.get("review_date"))
        rv_plat = display_value(review.get("platform"))
        rv_link = display_value(review.get("review_link"))
        rv_rem = display_value(review.get("remarks"))

        rv_data = [
            [Paragraph("Review Posted:", label_style), Paragraph(rv_posted, val_style),
             Paragraph("Review Date:", label_style), Paragraph(rv_date, val_style)],
            [Paragraph("Platform:", label_style), Paragraph(rv_plat, val_style),
             Paragraph("Review Link:", label_style), Paragraph(rv_link, val_style)],
            [Paragraph("Remarks:", label_style), Paragraph(rv_rem, val_style),
             Paragraph("", label_style), Paragraph("", val_style)]
        ]
        rv_table = Table(rv_data, colWidths=[1.3*inch, 2.3*inch, 1.3*inch, 2.3*inch])
        rv_table.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#F7FAFC')),
            ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#F7FAFC')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(rv_table)
        story.append(Spacer(1, 4))

        # SECTION 7: INTERVIEW & PLACEMENT DETAILS
        story.append(Paragraph("7. INTERVIEW & PLACEMENT DETAILS", section_title_style))
        plc_rows = [[
            Paragraph("<b>S.No</b>", label_style), Paragraph("<b>Company Name</b>", label_style), Paragraph("<b>Attended</b>", label_style),
            Paragraph("<b>Int Date</b>", label_style), Paragraph("<b>Result</b>", label_style), Paragraph("<b>Joined</b>", label_style),
            Paragraph("<b>Joined Date</b>", label_style), Paragraph("<b>Position</b>", label_style), Paragraph("<b>Salary (₹)</b>", label_style)
        ]]
        for c_num in [1, 2, 3]:
            p_rec = placements.get(c_num, {})
            sal_val = p_rec.get("salary")
            sal_str = format_currency(sal_val) if sal_val not in (None, "", "NIL") else "NIL"
            plc_rows.append([
                Paragraph(f"C{c_num}", val_style),
                Paragraph(display_value(p_rec.get("company_name")), val_style),
                Paragraph(display_value(p_rec.get("interview_attended")), val_style),
                Paragraph(display_value(p_rec.get("interview_date")), val_style),
                Paragraph(display_value(p_rec.get("interview_result")), val_style),
                Paragraph(display_value(p_rec.get("joined")), val_style),
                Paragraph(display_value(p_rec.get("joined_date")), val_style),
                Paragraph(display_value(p_rec.get("position")), val_style),
                Paragraph(sal_str, val_style)
            ])
        plc_table = Table(plc_rows, colWidths=[0.4*inch, 1.4*inch, 0.7*inch, 0.8*inch, 0.7*inch, 0.6*inch, 0.8*inch, 0.9*inch, 0.9*inch])
        plc_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EDF2F7')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0,0), (-1,-1), 2),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ]))
        story.append(plc_table)
        story.append(Spacer(1, 10))

        # Application Form Footer
        footer_text = f"""
        <font size="7" color="#718096">
        {INSTITUTE_ADDRESS} &nbsp;|&nbsp; Phone: {INSTITUTE_PHONE} &nbsp;|&nbsp; Email: {INSTITUTE_EMAIL} &nbsp;|&nbsp; Website: {INSTITUTE_WEBSITE}<br/>
        <i>Thank you for choosing New Premier CNC</i>
        </font>
        """
        story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor('#CBD5E0'), spaceBefore=4, spaceAfter=4))
        story.append(Paragraph(footer_text, ParagraphStyle('FooterStyle', parent=val_style, alignment=1)))

        doc.build(story)
        return str(output_path)

    def generate_application_form(self, student_id: str) -> str:
        """Alias generating standard printable application form."""
        return self.generate_student_master_record(student_id)

    def generate_monthly_fee_report_pdf(self, year: int, month: int) -> str:
        """Generates a professional A4 PDF Fee Collection Report for the selected month."""
        self.fm.reports_dir.mkdir(parents=True, exist_ok=True)
        report_data = self.db.get_monthly_fee_report(year, month)
        month_name = report_data["month_name"]
        
        output_path = self.fm.reports_dir / f"Fee_Report_{year}_{month:02d}.pdf"

        # File locking fallback
        if output_path.exists():
            try:
                with open(output_path, "a+"):
                    pass
            except IOError:
                output_path = self.fm.reports_dir / f"Fee_Report_{year}_{month:02d}_{int(time.time())}.pdf"

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36
        )
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'HeaderTitle', parent=styles['Heading1'],
            fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=colors.HexColor('#1A365D')
        )
        sub_title_style = ParagraphStyle(
            'HeaderSub', parent=styles['Normal'],
            fontName='Helvetica', fontSize=8, leading=11, textColor=colors.HexColor('#4A5568')
        )
        section_style = ParagraphStyle(
            'SectionTitle', parent=styles['Heading2'],
            fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=colors.HexColor('#1A365D'),
            spaceBefore=8, spaceAfter=4
        )
        label_style = ParagraphStyle('LabelStyle', fontName='Helvetica-Bold', fontSize=8, leading=10, textColor=colors.HexColor('#2D3748'))
        val_style = ParagraphStyle('ValStyle', fontName='Helvetica', fontSize=8, leading=10, textColor=colors.HexColor('#1A202C'))

        story = []

        # 1. Header — full-width navy strip (logo blends with matching navy background)
        NAVY = colors.HexColor('#1A365D')
        WHITE = colors.white
        LIGHT_BLUE = colors.HexColor('#BEE3F8')
        TOTAL_W = 7.0 * inch  # A4(595) - 36*2 margins = 523pt ≈ 7.26in; use 7.0 for safety
        LOGO_H = 0.9 * inch
        LOGO_W = LOGO_H * (706 / 656)
        LOGO_COL_W = LOGO_W + 0.2 * inch
        TEXT_COL_W = TOTAL_W - LOGO_COL_W

        logo_img = None
        if os.path.exists(self.fm.logo_path):
            try:
                logo_img = Image(self.fm.logo_path, width=LOGO_W, height=LOGO_H)
                logo_img.hAlign = 'CENTER'
            except Exception:
                logo_img = None

        w_hdr = ParagraphStyle('WH', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=WHITE)
        w_sub = ParagraphStyle('WS', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=11, textColor=LIGHT_BLUE)
        inst_p = Paragraph(INSTITUTE_NAME, w_hdr)
        detail_p = Paragraph(
            f"{INSTITUTE_ADDRESS}<br/>"
            f"Phone: {INSTITUTE_PHONE} &nbsp;|&nbsp; Email: {INSTITUTE_EMAIL}<br/>"
            f"Website: {INSTITUTE_WEBSITE} &nbsp;|&nbsp; <i>{INSTITUTE_TAGLINE}</i>",
            w_sub
        )

        if logo_img:
            hdr_data = [[logo_img, [inst_p, Spacer(1, 2), detail_p]]]
            hdr_cols = [LOGO_COL_W, TEXT_COL_W]
        else:
            hdr_data = [[[inst_p, Spacer(1, 2), detail_p]]]
            hdr_cols = [TOTAL_W]

        header_table = Table(hdr_data, colWidths=hdr_cols)
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), NAVY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),
            ('ALIGN', (1, 0), (1, 0), 'LEFT'),
            ('LEFTPADDING', (0, 0), (0, 0), 4),
            ('LEFTPADDING', (1, 0), (1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 6))

        # Title
        story.append(Paragraph(f"MONTHLY FEE COLLECTION REPORT — {month_name.upper()} {year}", title_style))
        story.append(Spacer(1, 6))

        # Summary Cards Table
        sum_data = [
            [Paragraph("Total Collection", label_style), Paragraph("Students Paid", label_style), Paragraph("Total Payments", label_style), Paragraph("BALANCE FEES", label_style)],
            [Paragraph(format_currency(report_data["total_collection"]), val_style),
             Paragraph(str(report_data["students_paid_count"]), val_style),
             Paragraph(str(report_data["num_payments"]), val_style),
             Paragraph(format_currency(report_data["outstanding_fees"]), val_style)]
        ]
        sum_table = Table(sum_data, colWidths=[1.75*inch, 1.75*inch, 1.75*inch, 1.75*inch])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EBF8FF')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#BEE3F8')),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ]))
        story.append(sum_table)
        story.append(Spacer(1, 8))

        # Detailed Payments Table
        story.append(Paragraph("ITEMIZED PAYMENT TRANSACTIONS", section_style))
        payments = report_data["payments"]
        if payments:
            pay_data = [[
                Paragraph("<b>Student ID</b>", label_style), Paragraph("<b>Student Name</b>", label_style),
                Paragraph("<b>Date</b>", label_style), Paragraph("<b>Mode</b>", label_style),
                Paragraph("<b>Receipt No</b>", label_style), Paragraph("<b>Amount</b>", label_style)
            ]]
            for p in payments:
                pay_data.append([
                    Paragraph(display_value(p.get("student_id")), val_style),
                    Paragraph(display_value(p.get("name")), val_style),
                    Paragraph(display_value(p.get("payment_date")), val_style),
                    Paragraph(display_value(p.get("payment_mode")), val_style),
                    Paragraph(display_value(p.get("receipt_no")), val_style),
                    Paragraph(format_currency(float(p.get("amount", 0.0))), val_style)
                ])
            pay_table = Table(pay_data, colWidths=[1.1*inch, 1.9*inch, 1.0*inch, 0.9*inch, 1.0*inch, 1.1*inch])
            pay_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EDF2F7')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
                ('TOPPADDING', (0,0), (-1,-1), 3),
                ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ]))
            story.append(pay_table)
        else:
            story.append(Paragraph("<i>No fee payment transactions recorded for this month.</i>", val_style))

        story.append(Spacer(1, 12))
        sig_text = "<b>Authorized Signatory</b><br/>" + INSTITUTE_NAME
        sig_p = Paragraph(sig_text, ParagraphStyle('Sig', parent=val_style, alignment=2))
        story.append(sig_p)

        doc.build(story)
        return str(output_path)

    def generate_annual_analytics_report_pdf(self, year: int) -> str:
        """Generates a complete annual analytics report PDF containing 12-month tables for fees and registrations."""
        self.fm.reports_dir.mkdir(parents=True, exist_ok=True)
        fee_analytics = self.db.get_all_12_months_fee_analytics(year)
        reg_analytics = self.db.get_all_12_months_student_registration_analytics(year)
        place_analytics = self.db.get_all_12_months_placement_analytics(year)

        output_path = self.fm.reports_dir / f"Annual_Analytics_{year}.pdf"

        # File locking fallback
        if output_path.exists():
            try:
                with open(output_path, "a+"):
                    pass
            except IOError:
                output_path = self.fm.reports_dir / f"Annual_Analytics_{year}_{int(time.time())}.pdf"

        doc = SimpleDocTemplate(
            str(output_path), pagesize=A4,
            leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36
        )
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle('HeaderTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=colors.HexColor('#1A365D'))
        sub_title_style = ParagraphStyle('HeaderSub', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=11, textColor=colors.HexColor('#4A5568'))
        section_style = ParagraphStyle('SectionTitle', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=10, leading=13, textColor=colors.HexColor('#1A365D'), spaceBefore=8, spaceAfter=4)
        label_style = ParagraphStyle('LabelStyle', fontName='Helvetica-Bold', fontSize=8, leading=10, textColor=colors.HexColor('#2D3748'))
        val_style = ParagraphStyle('ValStyle', fontName='Helvetica', fontSize=8, leading=10, textColor=colors.HexColor('#1A202C'))

        story = []

        # Header — full-width navy strip (logo blends with matching navy background)
        NAVY = colors.HexColor('#1A365D')
        WHITE = colors.white
        LIGHT_BLUE = colors.HexColor('#BEE3F8')
        TOTAL_W = 7.0 * inch
        LOGO_H = 0.9 * inch
        LOGO_W = LOGO_H * (706 / 656)
        LOGO_COL_W = LOGO_W + 0.2 * inch
        TEXT_COL_W = TOTAL_W - LOGO_COL_W

        logo_img = None
        if os.path.exists(self.fm.logo_path):
            try:
                logo_img = Image(self.fm.logo_path, width=LOGO_W, height=LOGO_H)
                logo_img.hAlign = 'CENTER'
            except Exception:
                logo_img = None

        w_hdr = ParagraphStyle('WH2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=WHITE)
        w_sub = ParagraphStyle('WS2', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=11, textColor=LIGHT_BLUE)
        inst_p = Paragraph(INSTITUTE_NAME, w_hdr)
        detail_p = Paragraph(
            f"{INSTITUTE_ADDRESS}<br/>"
            f"Phone: {INSTITUTE_PHONE} &nbsp;|&nbsp; Email: {INSTITUTE_EMAIL}<br/>"
            f"Website: {INSTITUTE_WEBSITE} &nbsp;|&nbsp; <i>{INSTITUTE_TAGLINE}</i>",
            w_sub
        )

        if logo_img:
            hdr_data = [[logo_img, [inst_p, Spacer(1, 2), detail_p]]]
            hdr_cols = [LOGO_COL_W, TEXT_COL_W]
        else:
            hdr_data = [[[inst_p, Spacer(1, 2), detail_p]]]
            hdr_cols = [TOTAL_W]

        header_table = Table(hdr_data, colWidths=hdr_cols)
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), NAVY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (0, 0), (0, 0), 'CENTER'),
            ('ALIGN', (1, 0), (1, 0), 'LEFT'),
            ('LEFTPADDING', (0, 0), (0, 0), 4),
            ('LEFTPADDING', (1, 0), (1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 6))

        story.append(Paragraph(f"ANNUAL ACADEMIC & FINANCIAL REPORT — {year}", title_style))
        story.append(Spacer(1, 6))

        # 1. 12-Month Fee Collection Table
        story.append(Paragraph("1. MONTHLY FEE COLLECTIONS (Based on Payment Date)", section_style))
        fee_data = [[
            Paragraph("<b>Month</b>", label_style), Paragraph("<b>Total Fees Collected</b>", label_style),
            Paragraph("<b>Students Paid</b>", label_style), Paragraph("<b>Number of Payments</b>", label_style)
        ]]
        for m in fee_analytics["months"]:
            fee_data.append([
                Paragraph(display_value(m["month"]), val_style),
                Paragraph(format_currency(m["total_collection"]), val_style),
                Paragraph(str(m["students_paid"]), val_style),
                Paragraph(str(m["num_payments"]), val_style)
            ])
        fee_data.append([
            Paragraph("<b>TOTAL YEAR</b>", label_style),
            Paragraph(f"<b>{format_currency(fee_analytics['total_year_collection'])}</b>", label_style),
            Paragraph(f"<b>{fee_analytics['total_students_paid']}</b>", label_style),
            Paragraph(f"<b>{fee_analytics['total_num_payments']}</b>", label_style)
        ])
        t_fee = Table(fee_data, colWidths=[1.75*inch, 2.0*inch, 1.5*inch, 1.75*inch])
        t_fee.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#EBF8FF')),
            ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#EDF2F7')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t_fee)
        story.append(Spacer(1, 8))

        # 2. 12-Month Student Registration Table
        story.append(Paragraph("2. MONTHLY STUDENTS JOINED (Based on Registration Date)", section_style))
        reg_data = [[
            Paragraph("<b>Month</b>", label_style), Paragraph("<b>New Students Registered</b>", label_style),
            Paragraph("<b>Placements Joined</b>", label_style)
        ]]
        for i, m in enumerate(reg_analytics["months"]):
            p_count = place_analytics["months"][i]["students_joined"]
            reg_data.append([
                Paragraph(display_value(m["month"]), val_style),
                Paragraph(str(m["students_registered"]), val_style),
                Paragraph(str(p_count), val_style)
            ])
        reg_data.append([
            Paragraph("<b>TOTAL YEAR</b>", label_style),
            Paragraph(f"<b>{reg_analytics['total_students_registered']}</b>", label_style),
            Paragraph(f"<b>{place_analytics['total_students_joined']}</b>", label_style)
        ])
        t_reg = Table(reg_data, colWidths=[2.5*inch, 2.25*inch, 2.25*inch])
        t_reg.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E6FFFA')),
            ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#EDF2F7')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t_reg)

        story.append(Spacer(1, 12))
        sig_text = "<b>Authorized Signatory</b><br/>" + INSTITUTE_NAME
        sig_p = Paragraph(sig_text, ParagraphStyle('Sig', parent=val_style, alignment=2))
        story.append(sig_p)

        doc.build(story)
        return str(output_path)

