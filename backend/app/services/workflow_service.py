from __future__ import annotations

import json

from app.agents.ats_review_agent import ATSReviewAgent
from app.agents.export_agent import ExportAgent
from app.agents.github_search_agent import GitHubSearchAgent
from app.agents.hr_review_agent import HRReviewAgent
from app.agents.interviewer_agent import InterviewerAgent
from app.agents.jd_parser_agent import JDParserAgent
from app.agents.learning_roadmap_agent import LearningRoadmapAgent
from app.agents.matching_agent import MatchingAgent
from app.agents.ocr_agent import OCRAgent
from app.agents.project_generator_agent import ProjectGeneratorAgent
from app.agents.reproduction_guide_agent import ReproductionGuideAgent
from app.agents.resume_parser_agent import ResumeParserAgent
from app.agents.resume_rewrite_agent import ResumeRewriteAgent
from app.services.file_service import output_dir_for_task
from app.services.version_validator import validate_resume_version


def run_full_workflow(task) -> dict:
    ocr_text = OCRAgent().run(task.jd_image_paths)
    jd_text = task.jd_text_override.strip() or ocr_text
    jd_structured = JDParserAgent().run(jd_text, task.job_title)
    if task.job_title and not jd_structured.get("job_title"):
        jd_structured["job_title"] = task.job_title

    resume_structured = ResumeParserAgent().run(task.resume_path)
    matching_report = MatchingAgent().run(jd_structured, resume_structured)
    missing_skill_analysis = {
        "missing_items": matching_report.get("missing_items", []),
        "risk_items": matching_report.get("risk_items", []),
        "strengthen_suggestions": matching_report.get("strengthen_suggestions", []),
        "resume_project_quality_score": resume_structured.get("project_quality_score", 0),
        "whether_need_generate_projects": resume_structured.get("whether_need_generate_projects", True),
    }

    github_references = GitHubSearchAgent().run(jd_structured)
    project_agent = ProjectGeneratorAgent()
    version_profiles = project_agent.build_version_profiles(jd_structured)
    project_versions = project_agent.generate_projects_for_versions(
        jd_structured,
        resume_structured,
        version_profiles,
        required_total_projects=8,
        required_new_projects=3,
    )

    rewrite_result = ResumeRewriteAgent().run_versions(jd_structured, resume_structured, matching_report, project_versions)
    resume_versions = rewrite_result["resume_versions"]

    validation_results = {}
    for index, version in enumerate(resume_versions):
        validation = validate_resume_version(version, resume_structured)
        if not validation["valid"]:
            # One deterministic regeneration pass. The generator is deterministic,
            # so remaining failures should be surfaced instead of silently exporting.
            regenerated = project_agent.generate_projects_for_versions(
                jd_structured,
                resume_structured,
                [version_profiles[index]],
                required_total_projects=8,
                required_new_projects=3,
            )
            regenerated_resume = ResumeRewriteAgent().run_versions(jd_structured, resume_structured, matching_report, regenerated)["resume_versions"][0]
            validation = validate_resume_version(regenerated_resume, resume_structured)
            resume_versions[index] = regenerated_resume
        validation_results[resume_versions[index]["version_name"]] = validation
        if not validation["valid"]:
            raise ValueError(f"Resume version validation failed: {resume_versions[index]['version_name']} -> {validation['errors']}")

    resume_versions = ATSReviewAgent().run_versions(jd_structured, resume_versions)
    resume_versions = HRReviewAgent().run_versions(jd_structured, matching_report, resume_versions)
    interview_questions_by_version = InterviewerAgent().run_versions(jd_structured, resume_versions)
    learning_roadmap_by_version = LearningRoadmapAgent().run_versions(matching_report, resume_versions)
    reproduction_guides_by_version = ReproductionGuideAgent().run_versions(resume_versions)
    resume_versions = ExportAgent().run_versions(task.id, resume_versions, task.resume_path, resume_structured)

    # Compatibility fields keep the previous frontend/API usable while the new
    # result structure becomes the primary V3 output.
    first_version = resume_versions[0]
    result = {
        "task_id": task.id,
        "jd_text": jd_text,
        "jd_structured": jd_structured,
        "resume_structured": resume_structured,
        "matching_report": matching_report,
        "missing_skill_analysis": missing_skill_analysis,
        "github_references": github_references,
        "version_profiles": version_profiles,
        "resume_versions": resume_versions,
        "validation_results": validation_results,
        "interview_questions_by_version": interview_questions_by_version,
        "learning_roadmap_by_version": learning_roadmap_by_version,
        "reproduction_guides_by_version": reproduction_guides_by_version,
        "generated_projects": first_version.get("projects", []),
        "optimized_resume_markdown": first_version.get("resume_markdown", ""),
        "change_log": first_version.get("change_log", []),
        "ats_review": first_version.get("ats_review", {}),
        "hr_review": first_version.get("hr_review", {}),
        "interview_questions": interview_questions_by_version.get(first_version["version_name"], []),
        "learning_roadmap": learning_roadmap_by_version.get(first_version["version_name"], {}),
        "reproduction_guides": reproduction_guides_by_version.get(first_version["version_name"], []),
        "output_files": dict(first_version.get("output_files", {})),
    }
    result_path = output_dir_for_task(task.id) / "result.json"
    result["output_files"]["result_json"] = str(result_path)
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result
