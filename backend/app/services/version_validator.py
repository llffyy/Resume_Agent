from __future__ import annotations


FORBIDDEN_CLAIMS = ["任职", "实习于", "服务百万", "百万用户", "提升营收", "生产环境上线", "企业级大规模生产落地", "带领团队"]


def validate_resume_version(version: dict, original_resume: dict, required_total_projects: int = 8, required_new_projects: int = 3) -> dict:
    errors: list[str] = []
    projects = version.get("projects", [])
    new_projects = [project for project in projects if project.get("is_new") is True]

    if version.get("project_count", len(projects)) != required_total_projects:
        errors.append(f"project_count must be {required_total_projects}")
    if len(projects) != required_total_projects:
        errors.append(f"projects length must be {required_total_projects}")
    if version.get("new_project_count", len(new_projects)) != required_new_projects:
        errors.append(f"new_project_count must be {required_new_projects}")
    if len(new_projects) != required_new_projects:
        errors.append(f"new projects length must be {required_new_projects}")

    for index, project in enumerate(new_projects, start=1):
        label = project.get("project_name") or project.get("name") or f"new project {index}"
        if not project.get("jd_match_keywords"):
            errors.append(f"{label}: missing jd_match_keywords")
        if not project.get("reproduction_steps"):
            errors.append(f"{label}: missing reproduction_steps")
        if not project.get("github_search_keywords"):
            errors.append(f"{label}: missing github_search_keywords")
        if not project.get("why_match_jd"):
            errors.append(f"{label}: missing why_match_jd")

    markdown = version.get("resume_markdown", "")
    original_personal = original_resume.get("personal_info", {})
    for field in ["name", "phone", "email", "school", "degree", "major", "graduation_time"]:
        value = original_personal.get(field)
        if value and value not in markdown:
            errors.append(f"personal_info changed or missing: {field}")

    for forbidden in FORBIDDEN_CLAIMS:
        if forbidden in markdown:
            errors.append(f"forbidden exaggerated claim: {forbidden}")

    return {"valid": not errors, "errors": errors}
