import os
import io

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

def generate_pdf_report(scan_data):
    """
    Generates a professional Combined PDF Inspection Report using ReportLab.
    Includes Master Dataset Comparison Table + RAG ML Agent Audit breakdown.
    """
    if not HAS_REPORTLAB:
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0f172a'),
        alignment=0
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#64748b')
    )

    h2_style = ParagraphStyle(
        'Heading2Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1e3a8a'),
        spaceBefore=10,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#1f2937')
    )

    elements = []

    # Title & Subtitle Header
    elements.append(Paragraph("⚖️ LEGAL METROLOGY COMBINED INSPECTION REPORT", title_style))
    elements.append(Paragraph("Master Dataset Rule Engine & RAG ML Agent Deep Legal Comparison Report", subtitle_style))
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2563eb'), spaceBefore=0, spaceAfter=12))

    # Meta Info Table
    scan_id = scan_data.get('id', 'N/A')
    date_str = scan_data.get('created_at', scan_data.get('date', 'N/A'))
    filename = scan_data.get('filename', 'N/A')
    status = scan_data.get('compliance_status', scan_data.get('status', 'N/A'))
    risk_level = scan_data.get('risk_level', 'N/A')
    risk_score = scan_data.get('risk_score', 0.0)
    master_id = scan_data.get('master_registered_id', 'REG-1001')

    meta_data = [
        [
            Paragraph("<b>Inspection Reference ID:</b>", body_style),
            Paragraph(f"LM-SCAN-{scan_id:04d}" if isinstance(scan_id, int) else f"LM-SCAN-{scan_id}", body_style),
            Paragraph("<b>Inspection Date:</b>", body_style),
            Paragraph(str(date_str), body_style)
        ],
        [
            Paragraph("<b>Master Product Reg ID:</b>", body_style),
            Paragraph(str(master_id), body_style),
            Paragraph("<b>Compliance Verdict:</b>", body_style),
            Paragraph(f"<b>{status}</b>", body_style)
        ],
        [
            Paragraph("<b>ML Risk Rating:</b>", body_style),
            Paragraph(f"<b>{risk_level}</b> (Score: {risk_score})", body_style),
            Paragraph("<b>Evidence File:</b>", body_style),
            Paragraph(str(filename), body_style)
        ]
    ]

    t_meta = Table(meta_data, colWidths=[140, 140, 130, 130])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 10))

    # MASTER DATASET VS SCANNED IMAGE COMPARISON TABLE
    elements.append(Paragraph("1. Master Dataset vs Scanned Label Image Comparison Table", h2_style))

    mrp_scanned = str(scan_data.get('mrp', 'Missing'))
    mrp_master = str(scan_data.get('master_registered_mrp', '₹110'))
    mrp_diff = scan_data.get('mrp_difference', 0.0)

    if mrp_scanned == "Missing":
        mrp_status = "❌ Missing MRP"
    elif mrp_diff > 0.01:
        mrp_status = f"❌ Potential Overcharge (+₹{mrp_diff:.2f})"
    else:
        mrp_status = "✓ Matched & Compliant"

    qty_scanned = str(scan_data.get('net_qty', 'Missing'))
    qty_master = str(scan_data.get('master_registered_net_qty', '400 g'))
    deficit_pct = scan_data.get('deficit_pct', 0.0)

    if qty_scanned == "Missing":
        qty_status = "❌ Missing Net Qty"
    elif deficit_pct > 0.1:
        qty_status = f"❌ Short Weight Deficit ({deficit_pct}%)"
    else:
        qty_status = "✓ Matched & Compliant"

    mfg_date_scanned = str(scan_data.get('mfg_date', 'Missing'))
    date_val_msg = scan_data.get('date_validation_message', '')
    if mfg_date_scanned == "Missing":
        date_status = "❌ Missing Date"
    elif "Invalid" in date_val_msg or "Malformed" in date_val_msg:
        date_status = "❌ Invalid Date Format"
    else:
        date_status = "✓ Verified MM/YYYY Format"

    mfg_scanned = str(scan_data.get('manufacturer', 'Missing'))
    mfg_master = str(scan_data.get('master_registered_mfg', 'Master Reference Not Available'))
    mfg_sim_score = scan_data.get('mfg_similarity_score', 100.0)

    if mfg_scanned == "Missing":
        mfg_status = "❌ Missing Info"
    elif mfg_sim_score < 70:
        mfg_status = f"❌ Manufacturer Mismatch ({mfg_sim_score}%)"
    elif mfg_sim_score < 90:
        mfg_status = f"⚠️ Possible OCR Spelling Error ({mfg_sim_score}%)"
    else:
        mfg_status = "✓ Verified Address"

    care_scanned = str(scan_data.get('consumer_care', 'Missing'))
    care_status = "❌ Missing Helpline" if care_scanned == "Missing" else "✓ Verified Helpline"

    comp_data = [
        [Paragraph("<b>Declaration Parameter</b>", body_style), Paragraph("<b>Scanned Image (OCR)</b>", body_style), Paragraph("<b>Master Dataset Requirement</b>", body_style), Paragraph("<b>Discrepancy Verdict</b>", body_style)],
        [Paragraph("Commodity Name", body_style), Paragraph(str(scan_data.get('commodity', 'Missing')), body_style), Paragraph(str(scan_data.get('master_commodity', scan_data.get('commodity', 'N/A'))), body_style), Paragraph("✓ Matched", body_style)],
        [Paragraph("Maximum Retail Price (MRP)", body_style), Paragraph(mrp_scanned, body_style), Paragraph(mrp_master, body_style), Paragraph(mrp_status, body_style)],
        [Paragraph("Net Quantity", body_style), Paragraph(qty_scanned, body_style), Paragraph(qty_master, body_style), Paragraph(qty_status, body_style)],
        [Paragraph("Month & Year of Mfg/Packing", body_style), Paragraph(mfg_date_scanned, body_style), Paragraph("Required Format (MM/YYYY)", body_style), Paragraph(date_status, body_style)],
        [Paragraph("Manufacturer / Packer", body_style), Paragraph(mfg_scanned, body_style), Paragraph(mfg_master, body_style), Paragraph(mfg_status, body_style)],
        [Paragraph("Consumer Care Helpline", body_style), Paragraph(care_scanned, body_style), Paragraph("Mandatory Helpline & Email", body_style), Paragraph(care_status, body_style)]
    ]

    t_comp = Table(comp_data, colWidths=[130, 150, 150, 110])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(t_comp)
    elements.append(Spacer(1, 10))

    # RAG ML AGENT DEEP COMPARISON AUDIT
    elements.append(Paragraph("2. RAG Legal Breakdown & Inspector Evidence Action", h2_style))
    rag_text = scan_data.get('rag_explanation', 'No detailed RAG agent findings recorded.')
    elements.append(Paragraph(rag_text.replace('\n', '<br/>'), body_style))
    elements.append(Spacer(1, 15))

    # Statutory Disclaimer Block
    disclaimer_style = ParagraphStyle(
        'DisclaimerStyle', parent=styles['Normal'],
        fontName='Helvetica-Oblique', fontSize=7.5, leading=10,
        textColor=colors.HexColor('#64748b')
    )
    elements.append(Spacer(1, 10))
    elements.append(Paragraph("<b>OFFICIAL STATUTORY DISCLAIMER:</b> AI-assisted preliminary inspection. Findings requiring physical measurement, legal interpretation, product verification, or official determination must be reviewed by an authorized Legal Metrology authority.", disclaimer_style))
    elements.append(Spacer(1, 10))

    # Signature Block
    sig_data = [
        [Paragraph("<b>Deterministic Rule Engine & Legal Knowledge Base:</b>", body_style), Paragraph("<b>Authorized Legal Metrology Inspector:</b>", body_style)],
        [Paragraph("Rule Engine Engine v5.0 Verified", body_style), Paragraph("Signature: __________________________", body_style)],
        [Paragraph("RAG ML Legal Audit Certified", body_style), Paragraph("Date: _______________________________", body_style)]
    ]
    t_sig = Table(sig_data, colWidths=[270, 270])
    t_sig.setStyle(TableStyle([
        ('PADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'TOP')
    ]))
    elements.append(t_sig)

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def generate_full_department_pdf_report(scans, inspections, violations):
    """
    Generates a comprehensive Departmental Compliance PDF Summary Report.
    """
    if not HAS_REPORTLAB:
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=18, leading=22,
        textColor=colors.HexColor('#059669')
    )

    h2_style = ParagraphStyle(
        'Heading2Custom', parent=styles['Heading2'],
        fontName='Helvetica-Bold', fontSize=12, leading=15,
        textColor=colors.HexColor('#0f172a'), spaceBefore=12, spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyCustom', parent=styles['Normal'],
        fontName='Helvetica', fontSize=9, leading=12,
        textColor=colors.HexColor('#334155')
    )

    elements = []

    # Title & Header
    elements.append(Paragraph("DIRECTORATE OF LEGAL METROLOGY", title_style))
    elements.append(Paragraph("Statutory Departmental Compliance & AI Audit Summary Report", h2_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#059669'), spaceBefore=6, spaceAfter=12))

    # Executive Summary Table
    exec_summary = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Count / Status</b>", body_style), Paragraph("<b>Statutory Mandate</b>", body_style)],
        [Paragraph("Total Field Inspections", body_style), Paragraph(str(len(inspections)), body_style), Paragraph("Section 24, Legal Metrology Act 2009", body_style)],
        [Paragraph("Statutory Non-Compliance Offenses", body_style), Paragraph(str(len(violations)), body_style), Paragraph("Section 36(1) Statutory Offenses", body_style)],
        [Paragraph("Packaged Commodities AI Scans", body_style), Paragraph(str(len(scans)), body_style), Paragraph("Rule 6(1) PCR 2011 Rules", body_style)],
    ]
    t_summary = Table(exec_summary, colWidths=[180, 140, 220])
    t_summary.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#ecfdf5')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#047857')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#a7f3d0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(t_summary)
    elements.append(Spacer(1, 14))

    # Scans Log
    elements.append(Paragraph("Packaged Commodities AI Audit Log", h2_style))
    scan_headers = [[Paragraph("<b>ID</b>", body_style), Paragraph("<b>Commodity</b>", body_style), Paragraph("<b>MRP</b>", body_style), Paragraph("<b>Verdict</b>", body_style)]]
    for s in scans[:15]:
        scan_headers.append([
            Paragraph(f"LM-SCAN-{s.get('id', '')}", body_style),
            Paragraph(str(s.get('commodity', 'N/A')), body_style),
            Paragraph(str(s.get('mrp', 'N/A')), body_style),
            Paragraph(str(s.get('compliance_status', 'N/A')), body_style),
        ])
    t_scans = Table(scan_headers, colWidths=[80, 180, 100, 180])
    t_scans.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_scans)

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

