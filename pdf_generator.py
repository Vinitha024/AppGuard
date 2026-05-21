import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_report(data, filename):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    
    score_style = ParagraphStyle(
        'ScoreStyle',
        parent=styles['Heading2'],
        textColor=colors.black,
        alignment=1
    )
    
    verdict_style = ParagraphStyle(
        'VerdictStyle',
        parent=styles['Heading3'],
        alignment=1
    )

    story = []

    # Title
    story.append(Paragraph(f"AppGuard Privacy Report: {data['name']}", title_style))
    story.append(Spacer(1, 20))

    # Score
    score = data['analysis']['score']
    if score < 50:
        score_style.textColor = colors.red
    elif score < 80:
        score_style.textColor = colors.orange
    else:
        score_style.textColor = colors.green
        
    story.append(Paragraph(f"Risk Score: {score}/100", score_style))
    story.append(Spacer(1, 10))
    
    # Verdict
    story.append(Paragraph(f"Verdict: {data['analysis']['verdict']}", verdict_style))
    story.append(Spacer(1, 30))

    # Permissions
    story.append(Paragraph("Permissions Breakdown", styles['Heading2']))
    story.append(Spacer(1, 10))

    for perm in data['analysis']['permissions']:
        cat = perm['category']
        color = "black"
        if cat == "Red": color = "red"
        elif cat == "Yellow": color = "orange"
        elif cat == "Green": color = "green"
        
        perm_text = f"<font color={color}><b>[{cat}] {perm['label']}</b></font>: {perm['desc']}"
        story.append(Paragraph(perm_text, styles['Normal']))
        story.append(Spacer(1, 5))

    story.append(Spacer(1, 20))

    # Policy Summary
    story.append(Paragraph("Privacy Policy Summary", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    if data['policy']['sells_data']:
        story.append(Paragraph("<font color=red><b>WARNING: Data may be sold or shared with third parties.</b></font>", styles['Normal']))
        story.append(Spacer(1, 5))

    for bullet in data['policy']['summary']:
        story.append(Paragraph(f"• {bullet}", styles['Normal']))
        story.append(Spacer(1, 5))
        
    if data['policy']['url']:
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"Full Policy URL: <a href='{data['policy']['url']}'>{data['policy']['url']}</a>", styles['Normal']))

    doc.build(story)
    return filename
