from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from docx import Document
from docx.document import Document as DocxDocument
from docx.oxml.ns import qn
from docx.shared import RGBColor
from docx.shared import Pt


def markdown_to_docx(markdown_text: str, path: Path) -> str:
    """Create an editable ATS-friendly docx from simple Markdown headings and bullets."""
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "微软雅黑"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    styles["Normal"].font.size = Pt(10.5)

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# "):
            doc.add_heading(line[2:].strip(), level=0)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=1)
        elif line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=2)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(line)

    doc.save(path)
    return str(path)


def resume_to_template_docx(template_path: str | Path, resume: dict, projects: list[dict], path: Path) -> str:
    """Write optimized resume content into the user's original docx template.

    The exporter keeps the template's first part untouched. For the current user
    template that means personal information, education background and career
    experience remain in their original formatting. Content from "项目经历"
    onward is replaced with the optimized project, skill and self-evaluation
    sections.
    """
    template = Path(template_path)
    if not template.exists() or template.suffix.lower() != ".docx":
        return markdown_to_docx(_render_plain_markdown(resume, projects), path)

    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(template, path)
    doc = Document(path)

    heading_sample = _find_sample_paragraph(doc, ["教育背景", "项目经历", "专业技能"])
    title_sample = _find_sample_after_heading(doc, "项目经历") or heading_sample
    body_sample = _find_body_sample(doc) or heading_sample

    start_index = _find_section_index(doc, "项目经历")
    if start_index is None:
        start_index = 0
    _remove_paragraphs_from(doc, start_index)

    _add_heading(doc, "项目经历", heading_sample)
    for project in projects:
        _add_project(doc, project, title_sample, body_sample)

    skills = resume.get("skills") or []
    if skills:
        _add_heading(doc, "专业技能", heading_sample)
        for skill in skills:
            _add_body_line(doc, skill, body_sample)

    summary = resume.get("summary")
    if summary:
        _add_heading(doc, "自我评价", heading_sample)
        _add_body_line(doc, summary, body_sample)

    doc.save(path)
    return str(path)


def _render_plain_markdown(resume: dict, projects: list[dict]) -> str:
    from app.services.markdown_service import render_resume_markdown

    return render_resume_markdown(resume, projects)


def _find_section_index(doc: DocxDocument, title: str) -> int | None:
    for index, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip() == title:
            return index
    return None


def _remove_paragraphs_from(doc: DocxDocument, start_index: int) -> None:
    for paragraph in list(doc.paragraphs)[start_index:]:
        element = paragraph._element
        parent = element.getparent()
        if parent is not None:
            parent.remove(element)


def _find_sample_paragraph(doc: DocxDocument, titles: list[str]):
    for title in titles:
        for paragraph in doc.paragraphs:
            if paragraph.text.strip() == title:
                return paragraph
    return doc.paragraphs[0] if doc.paragraphs else None


def _find_sample_after_heading(doc: DocxDocument, heading: str):
    start = _find_section_index(doc, heading)
    if start is None:
        return None
    for paragraph in doc.paragraphs[start + 1 :]:
        if paragraph.text.strip():
            return paragraph
    return None


def _find_body_sample(doc: DocxDocument):
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if "：" in text or ":" in text:
            return paragraph
    return None


def _copy_paragraph_format(target, sample) -> None:
    if sample is None:
        return
    target.style = sample.style
    target.alignment = sample.alignment
    target.paragraph_format.left_indent = sample.paragraph_format.left_indent
    target.paragraph_format.first_line_indent = sample.paragraph_format.first_line_indent
    target.paragraph_format.space_before = sample.paragraph_format.space_before
    target.paragraph_format.space_after = sample.paragraph_format.space_after
    target.paragraph_format.line_spacing = sample.paragraph_format.line_spacing


def _copy_run_format(target_run, sample_run) -> None:
    if sample_run is None:
        _set_font(target_run, bold=False)
        return
    target_run.bold = sample_run.bold
    target_run.italic = sample_run.italic
    target_run.underline = sample_run.underline
    target_run.font.name = sample_run.font.name or "微软雅黑"
    target_run._element.rPr.rFonts.set(qn("w:eastAsia"), sample_run.font.name or "微软雅黑")
    target_run.font.size = sample_run.font.size
    if sample_run.font.color and sample_run.font.color.rgb:
        target_run.font.color.rgb = sample_run.font.color.rgb


def _set_font(run, *, bold: bool | None = None, color: str | None = None) -> None:
    run.font.name = "微软雅黑"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def _add_heading(doc: DocxDocument, text: str, sample) -> None:
    paragraph = doc.add_paragraph()
    _copy_paragraph_format(paragraph, sample)
    sample_run = sample.runs[0] if sample is not None and sample.runs else None
    run = paragraph.add_run(text)
    _copy_run_format(run, sample_run)
    run.bold = True


def _add_project(doc: DocxDocument, project: dict, title_sample, body_sample) -> None:
    name = _clean(project.get("project_name") or project.get("name") or "项目")
    time = _clean(project.get("project_time") or project.get("time"))
    project_type = _clean(project.get("project_type"))
    title = name
    if time:
        title = f"{name}          {time}"
    if project_type:
        title = f"{title} | {project_type}"
    _add_title_line(doc, title, title_sample)

    _add_labeled_line(doc, "项目背景", project.get("background"), body_sample)
    _add_labeled_line(doc, "技术栈", project.get("tech_stack"), body_sample, sep="、")
    _add_labeled_line(doc, "我的职责", project.get("my_responsibilities") or project.get("my_role"), body_sample)
    _add_labeled_line(doc, "核心功能", project.get("core_features"), body_sample)
    _add_labeled_line(doc, "技术亮点", project.get("technical_highlights"), body_sample)
    _add_labeled_line(
        doc,
        "可量化成果",
        project.get("quantified_results") or project.get("measurable_results"),
        body_sample,
    )


def _add_title_line(doc: DocxDocument, text: str, sample) -> None:
    paragraph = doc.add_paragraph()
    _copy_paragraph_format(paragraph, sample)
    sample_run = sample.runs[0] if sample is not None and sample.runs else None
    run = paragraph.add_run(text)
    _copy_run_format(run, sample_run)
    run.bold = True


def _add_labeled_line(doc: DocxDocument, label: str, value: Any, sample, sep: str = "；") -> None:
    text = _join_items(value, sep=sep)
    if not text:
        return
    paragraph = doc.add_paragraph()
    _copy_paragraph_format(paragraph, sample)
    label_run = paragraph.add_run(f"{label}：")
    _set_font(label_run, bold=True, color="666666")
    body_run = paragraph.add_run(text)
    _set_font(body_run, bold=False, color="666666")


def _add_body_line(doc: DocxDocument, value: Any, sample) -> None:
    text = _join_items(value)
    if not text:
        return
    paragraph = doc.add_paragraph()
    _copy_paragraph_format(paragraph, sample)
    run = paragraph.add_run(text)
    _set_font(run, bold=False, color="666666")


def _clean(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _join_items(value: Any, sep: str = "；") -> str:
    if isinstance(value, list):
        return sep.join(_clean(item) for item in value if _clean(item))
    return _clean(value)
