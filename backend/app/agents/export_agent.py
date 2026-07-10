from __future__ import annotations

import re

from app.services.docx_service import markdown_to_docx, resume_to_template_docx
from app.services.file_service import output_dir_for_task
from app.services.markdown_service import save_markdown


class ExportAgent:
    def run(self, task_id: str, markdown_resume: str) -> dict:
        output_dir = output_dir_for_task(task_id)
        markdown_path = output_dir / "optimized_resume.md"
        docx_path = output_dir / "optimized_resume.docx"
        return {
            "markdown": save_markdown(markdown_resume, markdown_path),
            "docx": markdown_to_docx(markdown_resume, docx_path),
        }

    def run_versions(
        self,
        task_id: str,
        resume_versions: list[dict],
        template_path: str | None = None,
        resume_structured: dict | None = None,
    ) -> list[dict]:
        output_dir = output_dir_for_task(task_id)
        exported: list[dict] = []
        for index, version in enumerate(resume_versions):
            slug = self._version_slug(version.get("version_name", ""), index)
            markdown_path = output_dir / f"{slug}_resume.md"
            docx_path = output_dir / f"{slug}_resume.docx"
            markdown = version.get("resume_markdown", "")
            if template_path and resume_structured:
                resume_payload = dict(resume_structured)
                resume_payload["target"] = version.get("target_position") or resume_payload.get("target", "")
                resume_payload["summary"] = version.get("positioning") or resume_payload.get("summary", "")
                docx_output = resume_to_template_docx(template_path, resume_payload, version.get("projects", []), docx_path)
            else:
                docx_output = markdown_to_docx(markdown, docx_path)
            version_files = {
                "markdown": save_markdown(markdown, markdown_path),
                "docx": docx_output,
            }
            version["output_files"] = version_files
            exported.append(version)
        return exported

    def _version_slug(self, version_name: str, index: int) -> str:
        match = re.search(r"Version\s+([A-Z])", version_name, flags=re.I)
        if match:
            return f"version_{match.group(1).lower()}"
        return f"version_{chr(ord('a') + index)}"
