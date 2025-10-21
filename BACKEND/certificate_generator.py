from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
import qrcode
from io import BytesIO
import base64

class CertificateGenerator:
    def __init__(self):
        self.certificates_dir = 'certificates'
        if not os.path.exists(self.certificates_dir):
            os.makedirs(self.certificates_dir)
    
    def generate_certificate(self, certificate_data):
        """Generate PDF certificate"""
        filename = f"certificate_{certificate_data['certificate_id']}.pdf"
        filepath = os.path.join(self.certificates_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=30,
            alignment=1  # Center aligned
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#1e293b'),
            spaceAfter=20,
            alignment=1
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#64748b'),
            alignment=1
        )
        
        # Certificate content
        story.append(Paragraph("LearnAI", title_style))
        story.append(Paragraph("CERTIFICATE OF COMPLETION", heading_style))
        story.append(Spacer(1, 40))
        
        story.append(Paragraph("THIS CERTIFICATE IS PROUDLY PRESENTED TO", normal_style))
        story.append(Spacer(1, 20))
        
        # Student name
        name_style = ParagraphStyle(
            'NameStyle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#7c3aed'),
            spaceAfter=30,
            alignment=1
        )
        story.append(Paragraph(certificate_data['student_name'].upper(), name_style))
        
        story.append(Spacer(1, 20))
        story.append(Paragraph("FOR SUCCESSFULLY COMPLETING THE COURSE IN", normal_style))
        story.append(Spacer(1, 10))
        
        # Subject
        subject_style = ParagraphStyle(
            'SubjectStyle',
            parent=styles['Heading2'],
            fontSize=22,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=20,
            alignment=1
        )
        story.append(Paragraph(certificate_data['subject'].upper(), subject_style))
        
        # Course and score
        story.append(Paragraph(certificate_data['course'], normal_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"with a score of {certificate_data['score']}%", normal_style))
        
        story.append(Spacer(1, 40))
        
        # Completion date
        story.append(Paragraph(f"Completed on: {certificate_data['issued_date']}", normal_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"Certificate ID: {certificate_data['certificate_id']}", normal_style))
        
        story.append(Spacer(1, 60))
        
        # Signatures table
        signatures_data = [
            ['', ''],
            ['____________________', '____________________'],
            ['Sujal Padhy', 'Pratik Panigrahi'],
            ['Authorized Signature', 'Instructor Signature']
        ]
        
        signature_table = Table(signatures_data, colWidths=[3*inch, 3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        story.append(signature_table)
        
        # Generate QR Code
        qr_data = f"LearnAI Certificate\nID: {certificate_data['certificate_id']}\nStudent: {certificate_data['student_name']}\nCourse: {certificate_data['subject']}\nScore: {certificate_data['score']}%"
        qr_img = self.generate_qr_code(qr_data)
        
        # Build PDF
        doc.build(story)
        
        return filepath
    
    def generate_qr_code(self, data):
        """Generate QR code for certificate verification"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        return img

# Global certificate generator instance
certificate_generator = CertificateGenerator()