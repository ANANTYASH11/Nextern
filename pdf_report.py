"""
PDF Report Generator for 'Nextern'
Generates downloadable, shareable PDF risk intelligence reports using ReportLab.
"""

import io
from typing import Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable


def generate_risk_report_pdf(listing: Dict[str, Any]) -> io.BytesIO:
    """Generates a formatted PDF report for an internship opportunity."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1c4980')
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748b')
    )

    heading2_style = ParagraphStyle(
        'Heading2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#102a4e'),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    story = []

    # 1. Header Banner
    story.append(Paragraph("Nextern | Risk Verification Report", title_style))
    story.append(Paragraph("Verified internships, jobs and hackathons.", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2e6be6'), spaceAfter=15))

    # 2. Opportunity Overview Table
    company_name = listing.get('company', 'Unknown Company')
    role_title = listing.get('title', 'Unknown Role')
    score = listing.get('risk_score', 0)
    label = listing.get('risk_label', 'Likely Genuine')

    score_color = colors.HexColor('#10b981') if score < 30 else (colors.HexColor('#f59e0b') if score < 60 else colors.HexColor('#ef4444'))

    overview_data = [
        [Paragraph("<b>Company:</b>", body_style), Paragraph(str(company_name), body_style),
         Paragraph("<b>Risk Score:</b>", body_style), Paragraph(f"<b><font color='{score_color.hexval()}'>{score} / 100 ({label})</font></b>", body_style)],
        [Paragraph("<b>Role:</b>", body_style), Paragraph(str(role_title), body_style),
         Paragraph("<b>Work Mode:</b>", body_style), Paragraph(str(listing.get('work_mode', 'Remote')), body_style)],
        [Paragraph("<b>City / Location:</b>", body_style), Paragraph(str(listing.get('city', 'Bengaluru')), body_style),
         Paragraph("<b>Stipend:</b>", body_style), Paragraph(str(listing.get('stipend', 'Unspecified')), body_style)],
        [Paragraph("<b>Website:</b>", body_style), Paragraph(str(listing.get('website', 'None')), body_style),
         Paragraph("<b>Contact:</b>", body_style), Paragraph(str(listing.get('contact_email', 'None')), body_style)]
    ]

    overview_table = Table(overview_data, colWidths=[80, 190, 80, 180])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 15))

    # 3. Decision Advice Box
    rec_text = listing.get('risk_recommendation', 'Inspect recruiter identity before providing confidential information.')
    advice_box = Table([[
        Paragraph(f"<b>VERDICT: {label.upper()}</b><br/>{rec_text}", body_style)
    ]], colWidths=[530])
    advice_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#eff6ff') if score < 30 else (colors.HexColor('#fffbeb') if score < 60 else colors.HexColor('#fef2f2'))),
        ('BOX', (0, 0), (-1, -1), 1, score_color),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(advice_box)
    story.append(Spacer(1, 15))

    # 4. Itemized Risk Reasons Breakdown
    story.append(Paragraph("Risk Breakdown & Mathematical Weight Analysis", heading2_style))
    reasons = listing.get('risk_reasons', [])
    if isinstance(reasons, str):
        import json
        try:
            reasons = json.loads(reasons)
        except Exception:
            reasons = []

    reason_rows = [
        [Paragraph("<b>Weight</b>", body_style), Paragraph("<b>Signal / Rule Detected</b>", body_style), Paragraph("<b>Explanation</b>", body_style)]
    ]
    if not reasons:
        reason_rows.append([Paragraph("0", body_style), Paragraph("Clean Corporate Signals", body_style), Paragraph("No negative red flags detected.", body_style)])
    else:
        for r in reasons:
            w = r.get('weight', 0)
            sign = f"+{w}" if w > 0 else str(w)
            w_color = '#ef4444' if w > 0 else '#10b981'
            w_para = Paragraph(f"<b><font color='{w_color}'>{sign}</font></b>", body_style)
            reason_rows.append([
                w_para,
                Paragraph(str(r.get('title', '')), body_style),
                Paragraph(str(r.get('description', '')), body_style)
            ])

    reason_table = Table(reason_rows, colWidths=[60, 170, 300])
    reason_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(reason_table)
    story.append(Spacer(1, 15))

    # 5. Verified Senior Experiences Summary
    story.append(Paragraph("Verified Senior Experiences & Outcomes", heading2_style))
    experiences = listing.get('experiences', [])
    if not experiences:
        story.append(Paragraph("No senior experiences filed yet for this opportunity.", body_style))
    else:
        exp_rows = [
            [Paragraph("<b>Author</b>", body_style), Paragraph("<b>Outcome</b>", body_style), Paragraph("<b>Rating</b>", body_style), Paragraph("<b>Feedback</b>", body_style)]
        ]
        for exp in experiences[:4]:
            exp_rows.append([
                Paragraph(f"{exp.get('author_name', 'Student')}<br/><font color='#64748b'>{exp.get('college', '')}</font>", body_style),
                Paragraph(str(exp.get('outcome', 'genuine')).upper(), body_style),
                Paragraph(f"{exp.get('rating', 5)} / 5", body_style),
                Paragraph(str(exp.get('feedback', '')[:140]), body_style)
            ])
        exp_table = Table(exp_rows, colWidths=[120, 80, 50, 280])
        exp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8fafc')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(exp_table)

    story.append(Spacer(1, 20))

    # 6. Legal / Emergency Cybercrime Footer
    footer_text = (
        "<b>Emergency Cyber Financial Fraud Helpline:</b> Call <b>1930</b> immediately if you have transferred money.<br/>"
        "<b>National Cyber Crime Reporting Portal:</b> File formal evidence at <b>https://cybercrime.gov.in</b>."
    )
    footer_box = Table([[Paragraph(footer_text, body_style)]], colWidths=[530])
    footer_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#cbd5e1')),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(footer_box)

    doc.build(story)
    buffer.seek(0)
    return buffer
