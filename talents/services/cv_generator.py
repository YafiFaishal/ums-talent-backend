import os
from PIL import Image as PILImage
from io import BytesIO
import qrcode
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics import renderPDF
from django.utils import timezone

# Import models (PENTING!)
from talents.models import Skill, Experience


# ===== 🎨 COLOR SCHEME (MODERN & PROFESSIONAL) =====
PRIMARY_COLOR = colors.HexColor('#2C3E50')      # Dark Blue-Gray
SECONDARY_COLOR = colors.HexColor('#3498DB')    # Bright Blue
ACCENT_COLOR = colors.HexColor('#E74C3C')       # Red
LIGHT_GRAY = colors.HexColor('#ECF0F1')         # Light Background
DARK_GRAY = colors.HexColor('#7F8C8D')          # Text Gray
WHITE = colors.white
TEXT_COLOR = colors.HexColor('#2C3E50')


def create_progress_bar(percentage, width=200, height=12):
    """
    Create modern progress bar dengan gradient effect
    """
    drawing = Drawing(width, height)

    # Background bar (gray)
    bg_bar = Rect(0, 0, width, height)
    bg_bar.fillColor = LIGHT_GRAY
    bg_bar.strokeColor = None
    drawing.add(bg_bar)

    # Progress bar (gradient blue)
    if percentage > 0:
        progress_width = (percentage / 100) * width
        progress_bar = Rect(0, 0, progress_width, height)
        progress_bar.fillColor = SECONDARY_COLOR
        progress_bar.strokeColor = None
        drawing.add(progress_bar)

    return drawing


def generate_cv_pdf(profile):
    """
    🚀 Generate MODERN CV PDF with improved design

    Parameter: profile (Profile object) - BUKAN talent!
    Returns: BytesIO buffer with PDF
    """
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )

    # ===== GET DATA - FIX INI! =====
    user = profile.user  # Profile punya .user
    skills = Skill.objects.filter(profile=profile)  # Query manual
    experiences = Experience.objects.filter(
        profile=profile).order_by('-created_at')

    elements = []

    # ===== 🎨 STYLES =====
    styles = getSampleStyleSheet()

    # Title Style (Name)
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=28,
        textColor=PRIMARY_COLOR,
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )

    # Subtitle Style (Job Title)
    subtitle_style = ParagraphStyle(
        'SubTitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=SECONDARY_COLOR,
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica',
    )

    # Section Heading Style
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=SECONDARY_COLOR,
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold',
        borderPadding=8,
        leftIndent=0,
    )

    # ===== 📷 HEADER: Profile Photo =====
    if profile.foto:
        try:
            # Get photo path or URL
            if hasattr(profile.foto, 'path') and os.path.exists(profile.foto.path):
                foto_path = profile.foto.path
            else:
                foto_path = profile.foto.url

            img = RLImage(foto_path, 2*inch, 2*inch)
            elements.append(img)
            elements.append(Spacer(1, 12))
        except Exception as e:
            print(f"Photo error: {e}")

    # ===== 👤 NAME & TITLE =====
    full_name = profile.nama or user.username
    elements.append(Paragraph(full_name, title_style))

    # Job title or tagline
    # Pakai prodi as job title
    job_title = getattr(profile, 'prodi', 'Student')
    elements.append(Paragraph(job_title, subtitle_style))

    elements.append(Spacer(1, 12))

    # ===== 📧 PERSONAL INFO (Modern Table) =====
    elements.append(Paragraph("PERSONAL INFORMATION", heading_style))

    personal_data = [
        ['📧 Email', profile.kontak_email or user.email or '-'],
        ['📱 Phone', profile.phone or '-'],
        ['🎓 NIM', profile.nim or '-'],
        ['📚 Prodi', profile.prodi or '-'],
        ['📅 Angkatan', profile.angkatan or '-'],
    ]

    personal_table = Table(personal_data, colWidths=[2*inch, 3.5*inch])
    personal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), LIGHT_GRAY),
        ('TEXTCOLOR', (0, 0), (0, -1), PRIMARY_COLOR),
        ('TEXTCOLOR', (1, 0), (1, -1), TEXT_COLOR),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [WHITE, LIGHT_GRAY]),
        ('GRID', (0, 0), (-1, -1), 0.5, LIGHT_GRAY),
    ]))

    elements.append(personal_table)
    elements.append(Spacer(1, 18))

    # ===== 💪 SKILLS WITH PROGRESS BAR =====
    if skills.exists():
        elements.append(Paragraph("SKILLS & EXPERTISE", heading_style))

        for skill in skills:
            # Map level to percentage
            level_map = {
                'Beginner': 33,
                'Intermediate': 66,
                'Expert': 100,
                'Advanced': 80
            }
            percentage = level_map.get(skill.level, 50)

            # Skill name
            skill_name = Paragraph(
                f"<b>{skill.nama_skill}</b> ({skill.level})",
                styles['Normal']
            )

            # Progress bar
            progress_bar = create_progress_bar(
                percentage, width=180, height=10)

            # Combine in table
            skill_data = [[skill_name, progress_bar]]
            skill_table = Table(skill_data, colWidths=[2.5*inch, 2.5*inch])
            skill_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ]))

            elements.append(skill_table)

        elements.append(Spacer(1, 18))

    # ===== 💼 WORK EXPERIENCE =====
    if experiences.exists():
        elements.append(Paragraph("EXPERIENCE", heading_style))

        for exp in experiences:
            # Title
            exp_style = ParagraphStyle(
                'Experience',
                parent=styles['Normal'],
                fontSize=12,
                textColor=PRIMARY_COLOR,
                fontName='Helvetica-Bold',
                spaceAfter=4,
            )

            exp_para = Paragraph(
                f"<b>{exp.judul}</b> - {exp.tahun}", exp_style)
            elements.append(exp_para)

            # Description
            if exp.deskripsi:
                desc_style = ParagraphStyle(
                    'Description',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=DARK_GRAY,
                    leftIndent=20,
                    spaceAfter=12,
                )
                desc_para = Paragraph(exp.deskripsi, desc_style)
                elements.append(desc_para)

            elements.append(Spacer(1, 10))

    # ===== 📄 FOOTER =====
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=DARK_GRAY,
        alignment=TA_CENTER,
    )

    elements.append(Spacer(1, 20))
    footer_text = f"Generated on {timezone.now().strftime('%B %d, %Y')}"
    elements.append(Paragraph(footer_text, footer_style))

    # ===== 🏗️ BUILD PDF =====
    doc.build(elements)

    buffer.seek(0)
    return buffer
