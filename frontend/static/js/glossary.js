import { escHtml } from "./table.js";

export async function loadGlossary() {
  const res = await fetch("/glossary");
  const data = await res.json();
  const list = document.getElementById("glList");
  if (!list) return;

  if (!data.length) {
    list.innerHTML = `<div class="text-center text-[11px] text-slate-500 py-2">Trống</div>`;
    return;
  }

  list.innerHTML = data
    .map(
      (x) => `
    <div class="flex justify-between items-center rounded-2xl border border-[rgba(34,49,82,.9)] bg-[rgba(13,22,42,.65)] px-3 py-2 mb-2 group">
      <div class="text-[12px] truncate pr-2">
        <span class="text-slate-200">${escHtml(x.term_src)}</span>
        <i class="fas fa-arrow-right text-[10px] text-slate-600 mx-2"></i>
        <span class="text-emerald-300 font-black">${escHtml(x.term_dst)}</span>
      </div>
      <button onclick="deleteGlossary('${escHtml(x.term_src)}')"
              class="btn btn-danger w-9 h-9 rounded-xl flex items-center justify-center text-[12px]">
        <i class="fas fa-times"></i>
      </button>
    </div>
  `
    )
    .join("");
}

export async function addGlossary() {
  const src = document.getElementById("glSrc")?.value.trim() || "";
  const dst = document.getElementById("glDst")?.value.trim() || "";
  if (!src || !dst) return;

  await fetch("/glossary", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ term_src: src, term_dst: dst }),
  });

  const glSrc = document.getElementById("glSrc");
  const glDst = document.getElementById("glDst");
  if (glSrc) glSrc.value = "";
  if (glDst) glDst.value = "";

  await loadGlossary();
}

export async function deleteGlossary(t) {
  if (!confirm("Xóa?")) return;

  await fetch("/glossary/delete", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ term_src: t }),
  });

  await loadGlossary();
}
