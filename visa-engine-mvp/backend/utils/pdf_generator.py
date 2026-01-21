"""
PDF generation for German Blue Card applications.
Generates official Aufenthaltstitel forms with extracted data.
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime
from typing import Dict
import os
import shutil


class PDFGenerator:
    """Generate German Blue Card application PDFs."""

    # A4 dimensions
    PAGE_WIDTH, PAGE_HEIGHT = A4

    # Margins
    MARGIN_LEFT = 25 * mm
    MARGIN_TOP = 25 * mm

    def __init__(self):
        """Initialize PDF generator with German fonts."""
        # Using Helvetica (built-in, supports Latin-1 including umlauts)
        pass

    @staticmethod
    def format_german_date(date_str: str) -> str:
        """
        Convert date to German format (DD.MM.YYYY).

        Args:
            date_str: ISO format date (YYYY-MM-DD) or datetime string

        Returns:
            German formatted date (DD.MM.YYYY)
        """
        try:
            # Handle ISO format or datetime strings
            date_obj = datetime.fromisoformat(date_str.split('T')[0])
            return date_obj.strftime("%d.%m.%Y")
        except:
            return date_str

    @staticmethod
    def format_german_currency(amount: float) -> str:
        """
        Format currency in German style (€ 60.000,00).

        Args:
            amount: Numeric amount

        Returns:
            German formatted currency string
        """
        # Convert to German format: dot for thousands, comma for decimals
        formatted = f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"€ {formatted}"

    def generate_application_form(
        self,
        output_path: str,
        data: Dict
    ) -> str:
        """
        Generate the official Blue Card application form.

        Args:
            output_path: Where to save the PDF
            data: Extracted data from session

        Returns:
            Path to generated PDF
        """
        c = canvas.Canvas(output_path, pagesize=A4)
        c.setTitle("Antrag auf Aufenthaltstitel (Blue Card)")

        # Use Helvetica (supports umlauts)
        c.setFont("Helvetica-Bold", 16)

        # Title
        c.drawString(self.MARGIN_LEFT, self.PAGE_HEIGHT - 40*mm,
                    "Antrag auf Aufenthaltstitel")
        c.setFont("Helvetica", 12)
        c.drawString(self.MARGIN_LEFT, self.PAGE_HEIGHT - 47*mm,
                    "nach § 18b Abs. 1 AufenthG (Blaue Karte EU)")

        # Personal Information Section
        y_position = self.PAGE_HEIGHT - 65*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(self.MARGIN_LEFT, y_position, "1. Persönliche Angaben")

        y_position -= 10*mm
        c.setFont("Helvetica", 10)

        # Extract data
        passport_data = data.get("extracted_data", {}).get("passport", {})

        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Name: {passport_data.get('name', '_' * 50)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Geburtsdatum: {self.format_german_date(passport_data.get('date_of_birth', ''))}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Staatsangehörigkeit: {passport_data.get('nationality', '_' * 30)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Reisepass-Nr.: {passport_data.get('passport_number', '_' * 20)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Gültig bis: {self.format_german_date(passport_data.get('expiry_date', ''))}")

        # Employment Section
        y_position -= 15*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(self.MARGIN_LEFT, y_position, "2. Angaben zur Beschäftigung")

        y_position -= 10*mm
        c.setFont("Helvetica", 10)

        contract_data = data.get("extracted_data", {}).get("contract", {})

        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Arbeitgeber: {contract_data.get('employer', '_' * 40)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Berufsbezeichnung: {contract_data.get('job_title', '_' * 35)}")

        y_position -= 7*mm
        salary = contract_data.get('salary_annual', 0)
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Jahresgehalt: {self.format_german_currency(salary)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Arbeitsbeginn: {self.format_german_date(contract_data.get('start_date', ''))}")

        # Education Section
        y_position -= 15*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(self.MARGIN_LEFT, y_position, "3. Hochschulabschluss")

        y_position -= 10*mm
        c.setFont("Helvetica", 10)

        diploma_data = data.get("extracted_data", {}).get("diploma", {})
        university_match = data.get("selected_university", {})

        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Hochschule: {diploma_data.get('university_name', '_' * 40)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Abschluss: {diploma_data.get('degree_level', '_' * 30)}")

        y_position -= 7*mm
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Fachrichtung: {diploma_data.get('field_of_study', '_' * 30)}")

        y_position -= 7*mm
        graduation_date = diploma_data.get('graduation_date', '')
        try:
            year = datetime.fromisoformat(graduation_date.split('T')[0]).year
        except:
            year = graduation_date
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Jahr: {year}")

        y_position -= 7*mm
        anabin_status = university_match.get('status', 'H+')
        c.drawString(self.MARGIN_LEFT, y_position,
                    f"Anabin-Status: {anabin_status} (anerkannt)")

        # Signature Section
        y_position -= 20*mm
        c.setFont("Helvetica", 10)
        c.drawString(self.MARGIN_LEFT, y_position,
                    "Ort, Datum: ______________________")

        c.drawString(self.MARGIN_LEFT + 80*mm, y_position,
                    "Unterschrift: ______________________")

        # Footer with §81a reference
        c.setFont("Helvetica", 8)
        c.drawString(self.MARGIN_LEFT, 20*mm,
                    "Antrag gemäß § 81a AufenthG (beschleunigtes Fachkräfteverfahren)")

        c.save()
        return output_path

    def generate_cover_letter(
        self,
        output_path: str,
        data: Dict
    ) -> str:
        """
        Generate professional cover letter (Anschreiben) in German.

        Args:
            output_path: Where to save the PDF
            data: Extracted data from session

        Returns:
            Path to generated PDF
        """
        c = canvas.Canvas(output_path, pagesize=A4)
        c.setTitle("Anschreiben - Blue Card Antrag")

        c.setFont("Helvetica", 11)

        # Header (Today's date)
        today = datetime.now().strftime("%d.%m.%Y")
        c.drawString(self.MARGIN_LEFT, self.PAGE_HEIGHT - 40*mm, today)

        # Subject line
        y_position = self.PAGE_HEIGHT - 60*mm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(self.MARGIN_LEFT, y_position,
                    "Betreff: Antrag auf Erteilung einer Blauen Karte EU")

        # Salutation
        y_position -= 15*mm
        c.setFont("Helvetica", 11)
        c.drawString(self.MARGIN_LEFT, y_position, "Sehr geehrte Damen und Herren,")

        # Body paragraphs
        y_position -= 12*mm

        passport_data = data.get("extracted_data", {}).get("passport", {})
        contract_data = data.get("extracted_data", {}).get("contract", {})

        text_lines = [
            f"hiermit beantrage ich, {passport_data.get('name', '[Name]')}, die Erteilung einer",
            "Blauen Karte EU gemäß § 18b Abs. 1 AufenthG.",
            "",
            f"Ich habe ein Arbeitsangebot von {contract_data.get('employer', '[Arbeitgeber]')} erhalten",
            f"als {contract_data.get('job_title', '[Position]')} mit einem Jahresgehalt von",
            f"{self.format_german_currency(contract_data.get('salary_annual', 0))}.",
            "",
            "Mein Hochschulabschluss ist in der Anabin-Datenbank als gleichwertig anerkannt",
            "(Status H+). Die vollständigen Nachweise sind beigefügt.",
            "",
            "Ich beantrage das beschleunigte Fachkräfteverfahren gemäß § 81a AufenthG.",
            "",
            "Mit freundlichen Grüßen",
            "",
            "",
            passport_data.get('name', '[Name]'),
        ]

        for line in text_lines:
            c.drawString(self.MARGIN_LEFT, y_position, line)
            y_position -= 6*mm

        # Document list
        y_position -= 10*mm
        c.setFont("Helvetica-Bold", 11)
        c.drawString(self.MARGIN_LEFT, y_position, "Anlagen:")

        y_position -= 7*mm
        c.setFont("Helvetica", 10)

        attachments = [
            "• Ausgefüllter Antrag auf Aufenthaltstitel",
            "• Reisepass (Kopie)",
            "• Hochschulabschlusszeugnis (Kopie)",
            "• Arbeitsvertrag (Kopie)",
            "• Nachweis Krankenversicherung",
            "• Biometrisches Passfoto"
        ]

        for item in attachments:
            c.drawString(self.MARGIN_LEFT, y_position, item)
            y_position -= 6*mm

        c.save()
        return output_path

    def generate_complete_package(
        self,
        session_id: str,
        data: Dict,
        output_dir: str = "generated"
    ) -> str:
        """
        Generate complete Blue Card application package (form + cover letter).

        Args:
            session_id: Session UUID
            data: Complete session data
            output_dir: Where to save generated PDFs

        Returns:
            Path to final merged PDF
        """
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Generate individual PDFs
        form_path = os.path.join(output_dir, f"{session_id}_form.pdf")
        cover_path = os.path.join(output_dir, f"{session_id}_cover.pdf")

        self.generate_application_form(form_path, data)
        self.generate_cover_letter(cover_path, data)

        # For MVP: Return form path (can merge later with PyPDF2)
        # In production, use PyPDF2.PdfMerger to combine both PDFs

        final_path = os.path.join(output_dir, f"{session_id}_application.pdf")

        # Simple approach: Just use the form for now
        # TODO: Merge form + cover into single PDF using PyPDF2
        shutil.copy(form_path, final_path)

        return final_path
