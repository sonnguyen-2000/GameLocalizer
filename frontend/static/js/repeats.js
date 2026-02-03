import { escHtml, refreshTable, applyBatch } from "./table.js";

let repTimer = null;

export function reloadRepeatsDebounced() {
  clearTimeout(repTimer);
  repTimer = setTimeout(reloadRepeats, 350);
}

export async function reloadRepeats() {
  const list = document.getElementById("repList");
  const qEl = document.getElementById("repSearch");
  const q = qEl ? qEl.value || "" : "";
  const min = document.getElementById("repMin")?.value || "2";

  const res = await fetch(`/repeats?min=${min}&limit=50&q=${encodeURIComponent(q)}`);
  if (!res.ok) {
    if (list) list.innerHTML = `<div class="text-[11px] text-slate-500 text-center py-3">Chưa có project</div>`;
    return;
  }

  const data = await res.json();
  if (data.status !== "ok" || !data.items || !data.items.length) {
    if (list) list.innerHTML = `<div class="text-[11px] text-slate-500 text-center py-3">Không tìm thấy</div>`;
    return;
  }

  if (!list) return;

  list.innerHTML = data.items
    .map(
      (x, i) => `
    <div class="rounded-2xl border border-[rgba(34,49,82,.9)] bg-[rgba(13,22,42,.65)] p-3">
      <div class="flex items-center justify-between gap-2 mb-2">
        <span class="badge"><i class="fas fa-repeat"></i> x${x.count}</span>

        <button class="btn btn-success px-3 py-1.5 rounded-xl text-[11px] font-black"
                data-raw="${escHtml(x.raw)}"
                data-i="${i}"
                onclick="applyRepeatBtn(this)">
          APPLY
        </button>
      </div>

      <div class="text-[11px] text-slate-200 font-code mb-2 p-2 rounded-xl border border-[rgba(30,42,68,.7)] bg-[rgba(7,11,20,.55)] whitespace-pre-wrap break-words">
        ${escHtml(x.raw)}
      </div>

      <input id="rd-${i}" value="${escHtml(x.current_translation)}"
             class="input w-full rounded-xl px-3 py-2 text-[11px] text-emerald-200 font-code"
             placeholder="Nhập 1 bản dịch để apply cho tất cả câu giống nhau">
    </div>
  `
    )
    .join("");
}

export function applyRepeatBtn(btn) {
  const i = btn.getAttribute("data-i");
  const rawEsc = btn.getAttribute("data-raw") || "";

  // decode html entities back to text
  const txt = document.createElement("textarea");
  txt.innerHTML = rawEsc;
  const rawText = txt.value;

  const input = document.getElementById(`rd-${i}`);
  const dst = (input ? input.value : "").trim();
  if (!dst) return;

  applyRepeatOne(rawText, dst);
}

async function applyRepeatOne(raw, dst) {
  if (!dst) return;
  await fetch("/repeats/apply_one", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ raw, translated: dst }),
  });
  await refreshTable();
  reloadRepeatsDebounced();
}

export async function copyRepeatsJson() {
  const min = document.getElementById("repMin")?.value || "2";
  const res = await fetch(`/repeats/batch?min=${min}&limit=80`);
  const data = await res.json();
  if (data.status === "ok") {
    await navigator.clipboard.writeText(
      JSON.stringify(data.items.map((x) => ({ original: x.raw })), null, 2)
    );
    alert("Copied!");
  } else {
    alert(data.msg || "Copy lỗi");
  }
}

export async function applyRepeatsJson() {
  const box = document.getElementById("repPaste");
  if (!box) return;

  const txt = box.value;
  if (txt) {
    // reuse main applyBatch by moving to pasteBox
    const pasteBox = document.getElementById("pasteBox");
    if (pasteBox) pasteBox.value = txt;

    await applyBatch();

    box.value = "";
    box.classList.add("hidden");
  } else {
    box.classList.remove("hidden");
    box.focus();
  }
}
