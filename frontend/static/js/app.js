import {
  initTable,
  escHtml,
  onSearchInput,
  refreshTable,
  updateSingle,
  setFilter,
  changePageSize,
  prevPage,
  nextPage,
  loadProjects,
  selectProject,
  uploadFile,
  exportFile,
  copyBatch,
  applyBatch,
  reQaProject,
  resetProject,
  resetAllProjects,
} from "./table.js";

import {
  reloadRepeats,
  reloadRepeatsDebounced,
  applyRepeatBtn,
  copyRepeatsJson,
  applyRepeatsJson,
} from "./repeats.js";

import {
  loadGlossary,
  addGlossary,
  deleteGlossary,
} from "./glossary.js";

/** expose globals for inline HTML handlers */
window.escHtml = escHtml;

window.onSearchInput = onSearchInput;

window.refreshTable = refreshTable;
window.updateSingle = updateSingle;
window.setFilter = setFilter;

window.changePageSize = changePageSize;
window.prevPage = prevPage;
window.nextPage = nextPage;

window.loadProjects = loadProjects;
window.selectProject = selectProject;
window.uploadFile = uploadFile;
window.exportFile = exportFile;
window.copyBatch = copyBatch;
window.applyBatch = applyBatch;

window.reloadRepeats = reloadRepeats;
window.reloadRepeatsDebounced = reloadRepeatsDebounced;
window.applyRepeatBtn = applyRepeatBtn;
window.copyRepeatsJson = copyRepeatsJson;
window.applyRepeatsJson = applyRepeatsJson;

window.loadGlossary = loadGlossary;
window.addGlossary = addGlossary;
window.deleteGlossary = deleteGlossary;

window.reQaProject = reQaProject;
window.resetProject = resetProject;
window.resetAllProjects = resetAllProjects;

// -------- Boot overlay helpers --------
function setBoot(msg) {
  const el = document.getElementById("bootMsg");
  if (el) el.innerText = msg;
}

function hideBoot() {
  const ov = document.getElementById("bootOverlay");
  if (!ov) return;
  ov.style.transition = "opacity .18s ease";
  ov.style.opacity = "0";
  setTimeout(() => ov.remove(), 220);
}

async function waitForBackendHealth(timeoutMs = 6000) {
  // Optional: nếu bạn đã có /health thì check ở đây.
  // Nếu chưa có /health thì hàm này sẽ timeout và ta vẫn tiếp tục load UI.
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await fetch("/health", { cache: "no-store" });
      if (r.ok) {
        const j = await r.json();
        if (j && j.status === "ok") return true;
      }
    } catch (e) {}
    await new Promise((res) => setTimeout(res, 250));
  }
  return false;
}

window.onload = async () => {
  try {
    setBoot("Đang kiểm tra backend…");
    await waitForBackendHealth(6000); // không bắt buộc, có thì tốt

    setBoot("Đang tải danh sách project…");
    initTable();
    await loadProjects();

    setBoot("Đang tải glossary…");
    await loadGlossary();

    setBoot("Đang tải câu lặp…");
    await reloadRepeats();

    setBoot("Đang tải bảng dữ liệu…");
    await refreshTable();

    hideBoot();
  } catch (e) {
    console.error(e);
    setBoot("Có lỗi khi khởi động. Hãy F5 hoặc kiểm tra backend.");
    // giữ overlay để user đọc lỗi
  }
};
