import os
import uuid
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def create_pdf(text_content):
    os.makedirs("outputs", exist_ok=True)
    filename = f"outputs/complaint_{uuid.uuid4().hex[:8]}.pdf"
    
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=4))
    
    Story = []
    
    lines = text_content.split('\n')
    for line in lines:
        if not line.strip():
            Story.append(Spacer(1, 0.2 * inch))
            continue
            
        # Basic markdown-like to HTML-like conversion for ReportLab
        if line.startswith('**') and line.endswith('**'):
            line = f"<b>{line.strip('*')}</b>"
        elif line.startswith('#'):
            line = f"<b>{line.strip('# ')}</b>"
            
        # Also handle inline bold like **text**
        line = line.replace('**', '<b>', 1).replace('**', '</b>', 1)
        while '**' in line:
            line = line.replace('**', '<b>', 1).replace('**', '</b>', 1)
            
        p = Paragraph(line, styles["Normal"])
        Story.append(p)
        Story.append(Spacer(1, 0.05 * inch))
        
    doc.build(Story)
    return filename
