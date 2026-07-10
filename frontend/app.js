const API_BASE = "http://127.0.0.1:8000";

let currentTaskId = "";
let currentResult = null;
let currentVersionIndex = 0;

const form = document.getElementById("taskForm");
const runButton = document.getElementById("runButton");
const statusBadge = document.getElementById("statusBadge");
const taskIdNode = document.getElementById("taskId");
const detailDialog = document.getElementById("detailDialog");
const detailTitle = document.getElementById("detailTitle");
const detailBody = document.getElementById("detailBody");

const drawerMap = {
  jd: { title: "JD 解析结果", get: () => currentResult?.jd_structured || {} },
  matching: { title: "匹配度分析", get: () => currentResult?.matching_report || {} },
  missing: { title: "缺失技能分析", get: () => currentResult?.missing_skill_analysis || {} },
};

function setStatus(text) {
  statusBadge.textContent = text;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function listText(items, separator = "、") {
  return (items || []).filter(Boolean).join(separator);
}

function updateDownloadLinks(index) {
  const md = document.getElementById("downloadMd");
  const docx = document.getElementById("downloadDocx");
  md.href = `${API_BASE}/api/tasks/${currentTaskId}/download/markdown?version_index=${index}`;
  docx.href = `${API_BASE}/api/tasks/${currentTaskId}/download/docx?version_index=${index}`;
  md.classList.remove("disabled");
  docx.classList.remove("disabled");
}

function renderVersionTabs(versions) {
  const tabs = document.getElementById("versionTabs");
  tabs.innerHTML = versions.map((version, index) => `
    <button class="tab-button" type="button" data-index="${index}">
      ${escapeHtml(version.version_name || `Version ${index + 1}`)}
    </button>
  `).join("");

  tabs.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => renderVersion(Number(button.dataset.index)));
  });
}

function renderVersionOverview(version) {
  const ats = version.ats_review || {};
  const hr = version.hr_review || {};
  const score = ats.ats_score || ats.score || "-";
  const scoreClass = Number(score) >= 80 ? "" : "warning";

  return `
    <section class="version-overview">
      <div class="overview-card">
        <h3>${escapeHtml(version.version_name)}</h3>
        <p>${escapeHtml(version.positioning || "")}</p>
        <div class="pill-row">
          <span class="pill">目标：${escapeHtml(version.target_position || "AI 应用工程师")}</span>
          <span class="pill">项目 ${version.project_count || 0} 个</span>
          <span class="pill">新增 ${version.new_project_count || 0} 个</span>
        </div>
        <p><strong>项目策略：</strong>${escapeHtml(version.project_strategy || "")}</p>
      </div>
      <div class="score-panel">
        <div class="score-item">
          <span>ATS 分数</span>
          <span class="score-badge ${scoreClass}">${escapeHtml(score)}</span>
        </div>
        <div class="score-item">
          <span>HR 建议</span>
          <strong>${escapeHtml(hr.invite_recommendation || "待评估")}</strong>
        </div>
        <div class="score-item">
          <span>关键词覆盖</span>
          <strong>${escapeHtml(ats.keyword_coverage?.coverage_rate ?? "-")}%</strong>
        </div>
        <div class="score-item">
          <span>适合岗位</span>
          <strong>${escapeHtml((hr.suitable_job_types || []).slice(0, 2).join(" / ") || "-")}</strong>
        </div>
      </div>
    </section>
  `;
}

function renderProjects(projects) {
  return `
    <section class="project-section">
      ${(projects || []).map((project) => {
        const isNew = Boolean(project.is_new);
        const responsibilities = project.my_responsibilities || [project.my_role || ""];
        const results = project.quantified_results || project.measurable_results || [];
        return `
          <article class="project-card">
            <header>
              <h4>${escapeHtml(project.project_name || project.name || "未命名项目")}</h4>
              <span class="badge ${isNew ? "" : "muted"}">${isNew ? "新增" : "改写"}</span>
            </header>
            <div class="project-meta">
              <span>${escapeHtml(project.time || project.project_time || "")}</span>
              <span>${escapeHtml(project.project_type || "")}</span>
            </div>
            <p><strong>背景：</strong>${escapeHtml(project.background || "")}</p>
            <p><strong>职责：</strong>${escapeHtml(listText(responsibilities, "；"))}</p>
            <p><strong>核心功能：</strong>${escapeHtml(listText(project.core_features, "；"))}</p>
            <p><strong>技术亮点：</strong>${escapeHtml(listText(project.technical_highlights, "；"))}</p>
            <p><strong>成果：</strong>${escapeHtml(listText(results, "；"))}</p>
            <p><strong>复现：</strong>${escapeHtml(listText(project.reproduction_steps, "；"))}</p>
            <p><strong>适配 JD：</strong>${escapeHtml(project.why_match_jd || "")}</p>
            <div class="tag-list">
              ${(project.jd_match_keywords || project.tech_stack || []).slice(0, 10).map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("")}
            </div>
          </article>
        `;
      }).join("")}
    </section>
  `;
}

function renderResumePreview(version) {
  return `
    <aside class="preview-panel">
      <div class="panel-head">
        <h3>简历预览</h3>
        <span class="pill">Markdown</span>
      </div>
      <div class="resume-preview">${escapeHtml(version.resume_markdown || "")}</div>
    </aside>
  `;
}

function groupBy(items, key) {
  return (items || []).reduce((acc, item) => {
    const group = item[key] || "其他";
    acc[group] = acc[group] || [];
    acc[group].push(item);
    return acc;
  }, {});
}

function renderQuestions(questions) {
  const groups = groupBy(questions, "category");
  return Object.entries(groups).map(([category, items]) => `
    <details class="accordion">
      <summary>${escapeHtml(category)} · ${items.length} 题</summary>
      <div class="accordion-body">
        ${items.map((item) => `
          <div class="question-card">
            <strong>${escapeHtml(item.question)}</strong>
            <p>考察点：${escapeHtml(listText(item.assessment_points))}</p>
            <ul class="mini-list">
              ${(item.answer_points || []).map((point) => `<li>${escapeHtml(point)}</li>`).join("")}
            </ul>
          </div>
        `).join("")}
      </div>
    </details>
  `).join("");
}

function renderRoadmapBucket(title, items) {
  return `
    <details class="accordion">
      <summary>${title} · ${(items || []).length} 天</summary>
      <div class="accordion-body">
        ${(items || []).map((item) => `
          <div class="roadmap-card">
            <strong>第 ${escapeHtml(item.day)} 天：${escapeHtml(item.learning_goal)}</strong>
            <p>实操任务：${escapeHtml(item.practice_task)}</p>
            <p>产出物：${escapeHtml(item.deliverable)}</p>
            <p>简历提升：${escapeHtml(item.resume_improvement)}</p>
          </div>
        `).join("")}
      </div>
    </details>
  `;
}

function renderGuides(guides) {
  return (guides || []).map((guide) => `
    <details class="accordion">
      <summary>${escapeHtml(guide.project_name || "项目复现指南")}</summary>
      <div class="accordion-body">
        <div class="guide-card">
          <strong>项目简介</strong>
          <p>${escapeHtml(guide.project_intro || "")}</p>
          <strong>技术架构</strong>
          <p>${escapeHtml(guide.architecture || "")}</p>
          <strong>环境依赖</strong>
          <p>${escapeHtml(listText(guide.environment_dependencies))}</p>
          <strong>核心模块</strong>
          <p>${escapeHtml(listText(guide.core_modules, "；"))}</p>
          <strong>启动步骤</strong>
          <p>${escapeHtml(listText(guide.startup_steps, "；"))}</p>
          <strong>接口设计</strong>
          <p>${escapeHtml(listText(guide.api_design, "；"))}</p>
          <strong>GitHub 搜索关键词</strong>
          <p>${escapeHtml(listText(guide.github_search_keywords, "；"))}</p>
        </div>
      </div>
    </details>
  `).join("");
}

function renderReviewPanels(version, questions, roadmap, guides) {
  return `
    <section class="detail-section">
      <article class="review-card">
        <div class="panel-head">
          <h3>ATS / HR 评价</h3>
          <span class="pill">Review</span>
        </div>
        <p><strong>ATS 建议：</strong>${escapeHtml(listText(version.ats_review?.suggestions, "；"))}</p>
        <p><strong>HR 第一印象：</strong>${escapeHtml(version.hr_review?.first_impression || "")}</p>
        <p><strong>风险点：</strong>${escapeHtml(listText(version.hr_review?.risks, "；") || "暂无明显风险")}</p>
      </article>
      <article class="review-card">
        <div class="panel-head"><h3>面试题</h3><span class="pill">${(questions || []).length} 题</span></div>
        ${renderQuestions(questions)}
      </article>
      <article class="review-card">
        <div class="panel-head"><h3>学习路线</h3><span class="pill">7 / 30 / 100</span></div>
        ${renderRoadmapBucket("7 天冲刺计划", roadmap?.seven_days)}
        ${renderRoadmapBucket("30 天提升计划", roadmap?.thirty_days)}
        ${renderRoadmapBucket("100 天求职项目计划", roadmap?.hundred_days)}
      </article>
      <article class="review-card">
        <div class="panel-head"><h3>项目复现指南</h3><span class="pill">${(guides || []).length} 份</span></div>
        ${renderGuides(guides)}
      </article>
    </section>
  `;
}

function renderVersion(index) {
  currentVersionIndex = index;
  const version = currentResult.resume_versions[index];
  const questions = currentResult.interview_questions_by_version?.[version.version_name] || [];
  const roadmap = currentResult.learning_roadmap_by_version?.[version.version_name] || {};
  const guides = currentResult.reproduction_guides_by_version?.[version.version_name] || [];

  updateDownloadLinks(index);
  document.querySelectorAll(".tab-button").forEach((button, i) => {
    button.classList.toggle("active", i === index);
  });

  document.getElementById("versionContent").innerHTML = `
    ${renderVersionOverview(version)}
    <div class="content-columns">
      <div>
        <div class="panel-head">
          <h3>项目组合</h3>
          <span class="pill">8 个项目 · 3 个新增</span>
        </div>
        ${renderProjects(version.projects)}
        ${renderReviewPanels(version, questions, roadmap, guides)}
      </div>
      ${renderResumePreview(version)}
    </div>
  `;
}

function renderResult(result) {
  currentResult = result;
  const versions = result.resume_versions || [];

  document.getElementById("jdSummary").textContent = result.jd_structured?.job_title || "已解析";
  document.getElementById("matchSummary").textContent = `${result.matching_report?.score ?? "-"} 分`;
  const missing = result.missing_skill_analysis?.missing_items || [];
  document.getElementById("missingSummary").textContent = missing.length ? `${missing.length} 项` : "暂无";
  document.getElementById("versionStats").textContent = `${versions.length} 个版本已生成`;

  renderVersionTabs(versions);
  if (versions.length) renderVersion(0);
}

function showDetail(type) {
  if (!currentResult) return;
  const drawer = drawerMap[type];
  if (!drawer) return;
  detailTitle.textContent = drawer.title;
  detailBody.textContent = JSON.stringify(drawer.get(), null, 2);
  detailDialog.showModal();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus("正在创建任务...");
  const formData = new FormData(form);
  if (!form.querySelector("[name='allow_new_projects']").checked) {
    formData.set("allow_new_projects", "false");
  }

  const response = await fetch(`${API_BASE}/api/tasks/create`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    setStatus("创建失败");
    alert(await response.text());
    return;
  }
  const data = await response.json();
  currentTaskId = data.task_id;
  taskIdNode.textContent = currentTaskId;
  runButton.disabled = false;
  setStatus("任务已创建");
});

runButton.addEventListener("click", async () => {
  if (!currentTaskId) return;
  runButton.disabled = true;
  setStatus("多版本工作流处理中...");
  const response = await fetch(`${API_BASE}/api/tasks/${currentTaskId}/run`, { method: "POST" });
  if (!response.ok) {
    setStatus("运行失败");
    runButton.disabled = false;
    alert(await response.text());
    return;
  }
  setStatus("正在获取结果...");
  const resultResponse = await fetch(`${API_BASE}/api/tasks/${currentTaskId}/result`);
  const result = await resultResponse.json();
  renderResult(result);
  setStatus("已完成");
  runButton.disabled = false;
});

document.querySelectorAll("[data-drawer]").forEach((button) => {
  button.addEventListener("click", () => showDetail(button.dataset.drawer));
});

document.getElementById("closeDialog").addEventListener("click", () => {
  detailDialog.close();
});
