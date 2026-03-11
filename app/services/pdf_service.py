import os


def generate_resume_pdf(resume_data: dict, output_path: str) -> str:
    """Generate a PDF resume and return the file path."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
    except ImportError:
        raise RuntimeError("reportlab is not installed. Run: pip install reportlab")

    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            rightMargin=0.75*inch, leftMargin=0.75*inch,
                            topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    story = []

    name_style = ParagraphStyle("Name", fontSize=22, alignment=TA_CENTER,
                                 textColor=colors.HexColor("#1a1a2e"), spaceAfter=4, fontName="Helvetica-Bold")
    story.append(Paragraph(resume_data.get("name", "Your Name"), name_style))

    contact_style = ParagraphStyle("Contact", fontSize=10, alignment=TA_CENTER,
                                    textColor=colors.grey, spaceAfter=12)
    story.append(Paragraph(resume_data.get("contact", ""), contact_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a1a2e")))
    story.append(Spacer(1, 8))

    section_style = ParagraphStyle("Section", fontSize=13, fontName="Helvetica-Bold",
                                    textColor=colors.HexColor("#1a1a2e"), spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle("Body", fontSize=10, leading=14, spaceAfter=4)

    def add_section(title, content):
        story.append(Paragraph(title.upper(), section_style))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
        story.append(Spacer(1, 4))
        if isinstance(content, list):
            for item in content:
                story.append(Paragraph(f"- {item}", body_style))
        else:
            story.append(Paragraph(str(content), body_style))
        story.append(Spacer(1, 6))

    if resume_data.get("summary"):
        add_section("Summary", resume_data["summary"])
    if resume_data.get("skills"):
        add_section("Skills", resume_data["skills"])
    if resume_data.get("education"):
        add_section("Education", resume_data["education"])
    if resume_data.get("experience"):
        add_section("Experience", resume_data["experience"])
    if resume_data.get("projects"):
        add_section("Projects", resume_data["projects"])

    doc.build(story)
    return output_path
