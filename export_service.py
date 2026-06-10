"""
MyNotes - Export Service
Handles exporting notes to TXT, PDF, DOCX, HTML, Markdown, JSON formats.
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting notes in various formats."""

    def __init__(self):
        self.exports_dir = Path("exports")
        self.exports_dir.mkdir(exist_ok=True)

    def export_txt(self, note, filepath: str = None) -> str:
        """Export note as plain text."""
        if not filepath:
            filepath = self._default_path(note.title, "txt")
        content = f"{note.title}\n{'=' * len(note.title)}\n\n"
        content += f"Created: {note.created_at}\n"
        content += f"Updated: {note.updated_at}\n"
        if note.category_name:
            content += f"Category: {note.category_name}\n"
        if note.tags:
            content += f"Tags: {', '.join(note.tags)}\n"
        content += "\n" + "-" * 40 + "\n\n"
        content += note.content or ""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"Exported TXT: {filepath}")
        return filepath

    def export_html(self, note, filepath: str = None) -> str:
        """Export note as HTML."""
        if not filepath:
            filepath = self._default_path(note.title, "html")
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{note.title}</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; max-width: 800px;
          margin: 0 auto; padding: 40px; color: #1A1A2E; line-height: 1.8; }}
  h1 {{ color: #6C63FF; border-bottom: 2px solid #6C63FF; padding-bottom: 12px; }}
  .meta {{ color: #8888B0; font-size: 13px; margin-bottom: 24px; }}
  .tag {{ background: rgba(108,99,255,0.1); color: #6C63FF;
          padding: 2px 8px; border-radius: 4px; font-size: 12px; }}
  .content {{ font-size: 15px; }}
</style>
</head>
<body>
<h1>{note.title}</h1>
<div class="meta">
  <span>Created: {note.created_at}</span> &nbsp;·&nbsp;
  <span>Updated: {note.updated_at}</span>
  {f'&nbsp;·&nbsp;<span>Category: {note.category_name}</span>' if note.category_name else ''}
</div>
{' '.join(f'<span class="tag">#{t}</span>' for t in (note.tags or []))}
<div class="content">
{note.content_html or f'<p>{note.content}</p>'}
</div>
</body>
</html>"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return filepath

    def export_markdown(self, note, filepath: str = None) -> str:
        """Export note as Markdown."""
        if not filepath:
            filepath = self._default_path(note.title, "md")
        md = f"# {note.title}\n\n"
        md += f"> **Created:** {note.created_at}  \n"
        md += f"> **Updated:** {note.updated_at}  \n"
        if note.category_name:
            md += f"> **Category:** {note.category_name}  \n"
        if note.tags:
            md += f"> **Tags:** {' '.join('#' + t for t in note.tags)}  \n"
        md += "\n---\n\n"
        md += note.content or ""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md)
        return filepath

    def export_json(self, note, filepath: str = None) -> str:
        """Export note as JSON."""
        if not filepath:
            filepath = self._default_path(note.title, "json")
        data = {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            "content_html": note.content_html,
            "category": note.category_name,
            "tags": note.tags,
            "is_pinned": note.is_pinned,
            "is_favorite": note.is_favorite,
            "word_count": note.word_count,
            "char_count": note.char_count,
            "created_at": str(note.created_at),
            "updated_at": str(note.updated_at),
            "exported_at": datetime.now().isoformat(),
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return filepath

    def export_pdf(self, note, filepath: str = None) -> str:
        """Export note as PDF using reportlab."""
        if not filepath:
            filepath = self._default_path(note.title, "pdf")
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
            from reportlab.lib import colors
            from reportlab.lib.enums import TA_LEFT, TA_CENTER

            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=25*mm,
                leftMargin=25*mm,
                topMargin=20*mm,
                bottomMargin=20*mm,
            )

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "Title",
                parent=styles["Heading1"],
                fontSize=22,
                textColor=colors.HexColor("#6C63FF"),
                spaceAfter=6,
            )
            meta_style = ParagraphStyle(
                "Meta",
                parent=styles["Normal"],
                fontSize=9,
                textColor=colors.HexColor("#8888B0"),
                spaceAfter=12,
            )
            body_style = ParagraphStyle(
                "Body",
                parent=styles["Normal"],
                fontSize=12,
                leading=20,
                textColor=colors.HexColor("#1A1A2E"),
            )

            story = []
            story.append(Paragraph(note.title or "Untitled", title_style))

            meta_parts = [f"Created: {str(note.created_at)[:10]}"]
            if note.category_name:
                meta_parts.append(f"Category: {note.category_name}")
            if note.tags:
                meta_parts.append(f"Tags: {', '.join(note.tags)}")
            story.append(Paragraph("  ·  ".join(meta_parts), meta_style))
            story.append(HRFlowable(color=colors.HexColor("#E0E0F0"), thickness=1))
            story.append(Spacer(1, 12))

            # Clean content
            content = note.content or ""
            for para in content.split("\n\n"):
                para = para.strip()
                if para:
                    story.append(Paragraph(para.replace("\n", "<br/>"), body_style))
                    story.append(Spacer(1, 8))

            doc.build(story)
            logger.info(f"Exported PDF: {filepath}")

        except ImportError:
            # Fallback: save as text file
            logger.warning("reportlab not available, falling back to text export")
            filepath = filepath.replace(".pdf", "_fallback.txt")
            return self.export_txt(note, filepath)

        return filepath

    def export_docx(self, note, filepath: str = None) -> str:
        """Export note as DOCX."""
        if not filepath:
            filepath = self._default_path(note.title, "docx")
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor, Inches
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            doc = Document()
            doc.core_properties.author = "MyNotes"

            # Title
            title_para = doc.add_heading(note.title or "Untitled", level=1)
            title_para.runs[0].font.color.rgb = RGBColor(0x6C, 0x63, 0xFF)

            # Meta
            meta = doc.add_paragraph()
            meta.style = "Normal"
            meta_run = meta.add_run(
                f"Created: {str(note.created_at)[:10]}  |  "
                f"Words: {note.word_count}"
            )
            meta_run.font.size = Pt(9)
            meta_run.font.color.rgb = RGBColor(0x88, 0x88, 0xB0)

            if note.category_name or note.tags:
                cat_para = doc.add_paragraph()
                if note.category_name:
                    r = cat_para.add_run(f"Category: {note.category_name}  ")
                    r.font.size = Pt(9)
                if note.tags:
                    r = cat_para.add_run(f"Tags: {', '.join(note.tags)}")
                    r.font.size = Pt(9)

            doc.add_paragraph()  # spacer

            # Content
            content = note.content or ""
            for para_text in content.split("\n\n"):
                para_text = para_text.strip()
                if para_text:
                    p = doc.add_paragraph(para_text)
                    p.style = "Normal"
                    for run in p.runs:
                        run.font.size = Pt(12)

            doc.save(filepath)
            logger.info(f"Exported DOCX: {filepath}")

        except ImportError:
            logger.warning("python-docx not available, falling back to text export")
            filepath = filepath.replace(".docx", ".txt")
            return self.export_txt(note, filepath)

        return filepath

    def export_multiple_json(self, notes: List, filepath: str = None) -> str:
        """Export multiple notes as a single JSON file."""
        if not filepath:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = str(self.exports_dir / f"notes_export_{ts}.json")
        data = []
        for note in notes:
            data.append({
                "id": note.id,
                "title": note.title,
                "content": note.content,
                "content_html": note.content_html,
                "category": note.category_name,
                "tags": note.tags,
                "created_at": str(note.created_at),
                "updated_at": str(note.updated_at),
            })
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({"notes": data, "exported_at": datetime.now().isoformat()}, f,
                     indent=2, ensure_ascii=False)
        return filepath

    def _default_path(self, title: str, ext: str) -> str:
        safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in (title or "note"))
        safe_title = safe_title.strip()[:50]
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        return str(self.exports_dir / f"{safe_title}_{ts}.{ext}")
