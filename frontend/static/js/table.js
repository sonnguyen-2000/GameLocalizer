// ---------- shared state ----------
let currentFilter = "all";
let currentPage = 1;
let totalPages = 1;
let pageSize = 100;
let searchTimer = null;

// repeats debounce timer lives here so updateSingle can trigger it
let repTimer = null;

// ---------- utilities ----------
export function escHtml(s) {
  if (s === null || s === undefined) return "";
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function autoGrow(el) {
  if (!el) return;
  el.style.height = "auto";
  el.style.height = el.scrollHeight + "px";
}

function renderIssuesHtml(issues) {
  issues = issues || [];
  if (!issues.length) {
    return `<div class="mt-2"><span class="badge badge-ok"><i class="fas fa-check"></i> OK</span></div>`;
  }
  return `<div class="mt-2 flex flex-wrap gap-2">
    ${issues
      .map(
        (x) => `<span class="badge badge-err" title="${escHtml((x.items || []).join(", "))}">
         <i class="fas fa-exclamation-triangle"></i>${escHtml(
           String(x.type || "").replace("missing_", "Thiếu ")
         )}
      </span>`
      )
      .join("")}
  </div>`;
}

// ---------- init ----------
export function initTable() {
  // try read initial pageSize from select
  const ps = document.getElementById("pageSize");
  if (ps && ps.value) pageSize = parseInt(ps.value, 10) || 100;
}

// ---------- search ----------
export function onSearchInput() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    currentPage = 1;
    refreshTable();
  }, 250);
}

// ---------- projects ----------
export async function loadProjects() {
  const res = await fetch("/projects");
  const projects = await res.json();

  const curRes = await fetch("/projects/current");
  const cur = await curRes.json();

  const sel = document.getElementById("projectSelect");
  if (!sel) return;

  if (!projects.length) {
    sel.innerHTML = `<option value="">(Trống)</option>`;
    return;
  }

  sel.innerHTML = projects
    .map((p) => {
      const selected =
        cur.project_id && p.doc_id === cur.project_id ? "selected" : "";
      return `<option value="${p.doc_id}" ${selected}>${escHtml(
        p.name
      )}</option>`;
    })
    .join("");
}

export async function selectProject(pid) {
  if (!pid) return;
  await fetch("/projects/select", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: parseInt(pid, 10) }),
  });
  currentPage = 1;

  // glossary/repeats are in other modules but exposed globally
  if (window.loadGlossary) await window.loadGlossary();
  if (window.reloadRepeats) await window.reloadRepeats();

  await refreshTable();
}

// ---------- upload ----------
export async function uploadFile() {
  const input = document.getElementById("fileInput");
  const file = input?.files?.[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch("/upload", { method: "POST", body: formData });
  const data = await res.json();

  if (data.status !== "success") return alert(data.msg || "Upload lỗi");

  alert("Đã nạp " + data.count + " dòng.");
  currentPage = 1;
  await loadProjects();
  await refreshTable();

  if (window.reloadRepeats) await window.reloadRepeats();
  if (window.loadGlossary) await window.loadGlossary();
}

// ---------- paging ----------
export function changePageSize(v) {
  pageSize = parseInt(v, 10);
  currentPage = 1;
  refreshTable();
}

export function prevPage() {
  if (currentPage > 1) {
    currentPage--;
    refreshTable();
  }
}

export function nextPage() {
  if (currentPage < totalPages) {
    currentPage++;
    refreshTable();
  }
}

// ---------- table ----------
export async function refreshTable() {
  const query = document.getElementById("search")?.value || "";
  const res = await fetch(
    `/data?filter=${currentFilter}&q=${encodeURIComponent(
      query
    )}&page=${currentPage}&page_size=${pageSize}`
  );
  const data = await res.json();

  const container = document.getElementById("dataTable");
  if (!container) return;

  if (data.status === "error") {
    container.innerHTML = `<div class="p-10 text-center text-slate-500">${escHtml(
      data.msg
    )}</div>`;
    return;
  }

  const stats = document.getElementById("stats");
  if (stats) {
    stats.innerHTML = `${data.done}<span class="text-slate-500 text-sm">/${data.total}</span>`;
  }

  totalPages = data.total_pages || 1;

  const pageInfo = document.getElementById("pageInfo");
  if (pageInfo) pageInfo.innerText = `Page ${data.page}/${totalPages}`;

  const rangeInfo = document.getElementById("rangeInfo");
  if (rangeInfo)
    rangeInfo.innerText = `SHOWING ${data.start_index}-${data.end_index} OF ${data.filtered_total} (FILTERED)`;

  if (data.filtered_total === 0) {
    container.innerHTML = `<div class="p-20 text-center text-slate-500 font-black uppercase tracking-widest">Không tìm thấy dữ liệu</div>`;
    return;
  }

  container.innerHTML = data.items
    .map((item) => {
      const issueHtml = renderIssuesHtml(item.issues || []);
      const lenClass = item.len_tr > 0 ? "text-slate-500" : "text-slate-700";

      return `
        <div class="row-card rounded-2xl p-4 grid grid-cols-12 gap-4 items-start group relative" id="row-${item.id}">
          <div class="col-span-1 pt-1">
            <div class="text-[10px] font-code text-slate-500 select-none">#${item.id}</div>
          </div>

          <div class="col-span-2 pt-1">
            <div class="text-[11px] font-black text-cyan-200 font-code truncate" title="${escHtml(
              item.handle
            )}">${escHtml(item.handle)}</div>
            <div class="mt-2">
              <span class="badge">${item.len_raw ? "RAW " + item.len_raw : "RAW 0"}</span>
            </div>
          </div>

          <div class="col-span-4">
            <div class="raw-box text-xs text-slate-200 font-code bg-[rgba(7,11,20,.55)] p-3 rounded-2xl border border-[rgba(30,42,68,.75)] whitespace-pre-wrap break-words">
              ${escHtml(item.raw)}
            </div>
          </div>

          <div class="col-span-5">
            <textarea rows="1" oninput="autoGrow(this)" onchange="updateSingle(${item.id}, this.value, this)"
              class="input w-full rounded-2xl px-3 py-2 text-sm text-emerald-200 focus:border-indigo-400 resize-none overflow-hidden min-h-[46px] font-code placeholder-slate-600"
              placeholder="Nhập bản dịch...">${escHtml(
                item.translated || ""
              )}</textarea>

            <div class="flex justify-between items-start">
              <div id="issues-${item.id}">${issueHtml}</div>
              <div class="text-[10px] font-black ${lenClass} mt-2 mr-1" id="len-${item.id}">LEN: ${item.len_tr}/${item.len_raw}</div>
            </div>
          </div>
        </div>
      `;
    })
    .join("");

  // autoGrow for all textareas
  container.querySelectorAll("textarea").forEach(autoGrow);

  // expose autoGrow in global for inline oninput
  window.autoGrow = autoGrow;
}

export async function updateSingle(id, val, el) {
  const res = await fetch("/update_single", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id, translated: val }),
  });
  const out = await res.json();
  if (out.status !== "ok") return;

  // update UI
  el.classList.toggle("text-emerald-200", val.trim().length > 0);

  const issuesBox = document.getElementById(`issues-${id}`);
  if (issuesBox) issuesBox.innerHTML = renderIssuesHtml(out.issues);

  const lenBox = document.getElementById(`len-${id}`);
  if (lenBox) lenBox.innerText = `LEN: ${out.len_tr}/${out.len_raw}`;

  if (out.done !== undefined) {
    const stats = document.getElementById("stats");
    if (stats) {
      stats.innerHTML = `${out.done}<span class="text-slate-500 text-sm">/${out.total}</span>`;
    }
  }

  // debounce repeats reload
  clearTimeout(repTimer);
  repTimer = setTimeout(() => {
    if (window.reloadRepeats) window.reloadRepeats();
  }, 350);
}

// ---------- filter ----------
export function setFilter(mode) {
  currentFilter = mode;
  currentPage = 1;

  const btnAll = document.getElementById("btnAll");
  const btnNone = document.getElementById("btnNone");
  const btnIssues = document.getElementById("btnIssues");

  if (btnAll) {
    btnAll.className = `px-4 py-2 rounded-xl text-[12px] font-black transition-all ${
      mode === "all"
        ? "bg-indigo-600 text-white"
        : "text-slate-300 hover:text-white"
    }`;
  }
  if (btnNone) {
    btnNone.className = `px-4 py-2 rounded-xl text-[12px] font-black transition-all ${
      mode === "none"
        ? "bg-slate-700 text-white"
        : "text-slate-300 hover:text-white"
    }`;
  }
  if (btnIssues) {
    btnIssues.className = `px-4 py-2 rounded-xl text-[12px] font-black transition-all ${
      mode === "issues"
        ? "bg-slate-700 text-amber-300"
        : "text-slate-300 hover:text-amber-300"
    }`;
  }

  refreshTable();
}

// ---------- batch ----------
export async function copyBatch() {
  const size = document.getElementById("batchSize")?.value || "30";
  const res = await fetch("/get_batch?size=" + size);
  const batch = await res.json();
  if (!batch.length) return alert("Hết dòng chưa dịch.");

  const prompt = document.getElementById("promptText")?.value || "";

  const glRes = await fetch("/glossary");
  const glossary = await glRes.json();

  const glossaryText = glossary.length
    ? "\n\nGLOSSARY:\n" +
      glossary.map((g) => `- "${g.term_src}" => "${g.term_dst}"`).join("\n")
    : "";

  await navigator.clipboard.writeText(
    prompt + glossaryText + "\n\nDATA:\n" + JSON.stringify(batch, null, 2)
  );

  alert(`Đã copy ${batch.length} dòng.`);
}

export async function applyBatch() {
  const box = document.getElementById("pasteBox");
  const jsonText = box?.value || "";
  if (!jsonText) return;

  const res = await fetch("/apply_ai", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ json_data: jsonText }),
  });

  const result = await res.json();
  if (result.status === "ok") {
    if (box) box.value = "";
    await refreshTable();
    if (window.reloadRepeats) await window.reloadRepeats();
    alert(`Đã áp dụng ${result.count} dòng.`);
  } else {
    alert(result.msg || "Apply lỗi");
  }
}

export function exportFile() {
  window.location.href = "/export";
}

// ---------- maintenance ----------
export async function reQaProject() {
  if (!confirm("Re-QA?")) return;
  await fetch("/re_qa_project", { method: "POST" });
  await refreshTable();
}

export async function resetProject() {
  if (!confirm("Reset Project?")) return;
  await fetch("/reset_project", { method: "POST" });
  await refreshTable();
  if (window.reloadRepeats) await window.reloadRepeats();
}

export async function resetAllProjects() {
  if (!confirm("XÓA TẤT CẢ PROJECT + DỮ LIỆU? Không thể hoàn tác.")) return;
  const res = await fetch("/reset_all", { method: "POST" });
  const data = await res.json();
  if (data.status === "ok") {
    alert("Đã xóa tất cả project.");
    currentPage = 1;
    await loadProjects();
    if (window.loadGlossary) await window.loadGlossary();
    if (window.reloadRepeats) await window.reloadRepeats();
    await refreshTable();
  } else {
    alert(data.msg || "Reset all lỗi");
  }
}
