"use strict";
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
let S = null, slug = null, source = null;
const picked = new Set();

const STATUS = { running: ["⚙", "Đang chạy"], queued: ["⏳", "Xếp hàng"], waiting: ["✋", "Chờ bạn duyệt"], failed: ["⚠", "Lỗi"], idle: ["⏸", "Đã dừng"], done: ["✔", "Hoàn thành"] };
const STEP = { pending: "Chưa tới", running: "Đang làm", waiting: "Chờ bạn", done: "Xong", failed: "Lỗi", stopped: "Đã dừng", skipped: "Có sẵn" };
const ZONES = [
  { id: "write", name: "Biên kịch", stages: ["pitch", "gate_script", "policy", "voice"], x: 190, y: 120, art: "book" },
  { id: "build", name: "Dựng cảnh", stages: ["sets", "shots", "scenes", "stills", "review", "gate_stills"], x: 1010, y: 120, art: "plan" },
  { id: "render", name: "Xưởng render", stages: ["render", "sound", "finish"], x: 190, y: 405, art: "gear" },
  { id: "check", name: "Kiểm định & đăng", stages: ["publish", "gate_final"], x: 1010, y: 405, art: "shield" },
];

const dur = s => { s = Math.round(s || 0); return s < 60 ? `${s}s` : s < 3600 ? `${Math.floor(s / 60)}p ${String(s % 60).padStart(2, "0")}s` : `${Math.floor(s / 3600)}g ${Math.floor(s % 3600 / 60)}p`; };
const k = n => n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1000 ? (n / 1000).toFixed(1) + "k" : String(n || 0);
const tokens = u => (u.in || 0) + (u.out || 0) + (u.cache_write || 0);
const pill = st => `<span class="pill ${st}">${STATUS[st][0]} ${STATUS[st][1]}</span>`;
const file = (p, f, v = "") => `/api/file?p=${encodeURIComponent(p)}&f=${encodeURIComponent(f)}&v=${encodeURIComponent(v)}`;
function set(el, html) { if (el && el._html !== html) { el._html = html; el.innerHTML = html; return true; } return false; }
function toast(text) { const t = $("#toast"); t.textContent = text; t.style.display = "block"; clearTimeout(t._h); t._h = setTimeout(() => t.style.display = "none", 4200); }

async function post(url, body = {}) {
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { toast(d.error || `Lỗi ${r.status}`); throw new Error(d.error); }
  return d;
}
const act = (name, body) => post(`/api/projects/${slug}/${name}`, body);

// ---- live connection ----------------------------------------------------------------------
function connect() {
  source?.close();
  source = new EventSource("/api/events" + (slug ? `?p=${encodeURIComponent(slug)}` : ""));
  source.onmessage = e => { S = JSON.parse(e.data); render(); };
  source.onerror = () => set($("#health"), `<div class="meter bad">Mất kết nối<b>Server đã tắt?</b></div>`);
}
function route() {
  const m = location.hash.match(/^#\/p\/([a-z0-9-]+)/);
  slug = m ? m[1] : null;
  picked.clear();
  const v = $("#view"); v.innerHTML = ""; v._html = null; v.dataset.page = "";
  connect();
}
addEventListener("hashchange", route);

function render() {
  health();
  if (slug) filmPage(); else overview();
}

function health() {
  const s = S.system, used = s.ram_total - s.ram_free;
  const meter = (label, value, pct, bad) => `<div class="meter ${bad ? "bad" : ""}">${label}<b class="num">${value}</b>${pct == null ? "" : `<i><span style="width:${Math.min(100, pct)}%"></span></i>`}</div>`;
  const names = { blender: "Blender", ffmpeg: "FFmpeg", claude: "Claude Code", kit: "Story kit", ctc: "Model khớp từ" };
  const missing = Object.keys(names).filter(n => !s.tools[n]).map(n => names[n]);
  set($("#health"), meter("CPU", s.cpu == null ? "…" : s.cpu + "%", s.cpu, false)
    + meter("RAM", `${used.toFixed(1)} / ${s.ram_total.toFixed(0)} GB`, 100 * used / s.ram_total, s.ram_free < 2)
    + meter("Ổ phim còn", `${s.disk_free} GB`, null, s.disk_free < 5)
    + meter("Công cụ", missing.length ? "Thiếu " + esc(missing.join(", ")) : "Đủ", null, missing.length > 0));
}

// ---- overview -------------------------------------------------------------------------------
function sumUsage(list) {
  const out = {};
  for (const p of list) for (const [m, u] of Object.entries(p.usage)) {
    const t = out[m] ||= { in: 0, out: 0, cache_read: 0, cache_write: 0, cost: 0, calls: 0 };
    for (const key in t) t[key] += u[key] || 0;
  }
  return out;
}
function usagePanel(usage) {
  const rows = ["opus", "sonnet", "haiku"].filter(m => usage[m]);
  if (!rows.length) return `<p class="muted">Chưa gọi Claude lần nào.</p>`;
  const total = rows.reduce((a, m) => a + tokens(usage[m]), 0);
  return `<div class="kpi num">${k(total)} <span class="small muted">token mới</span></div>
    <div class="stack" aria-hidden="true">${rows.map(m => `<i class="${m}" style="flex:${tokens(usage[m])}" title="${m}: ${k(tokens(usage[m]))}"></i>`).join("")}</div>
    <table><tr><th>Model</th><th>Lần gọi</th><th>Vào + ghi cache</th><th>Ra</th><th>Đọc cache</th><th>Quy đổi giá API</th></tr>
    ${rows.map(m => { const u = usage[m]; return `<tr><td><span class="model ${m}">${m}</span></td><td>${u.calls}</td><td>${k(u.in + u.cache_write)}</td><td>${k(u.out)}</td><td>${k(u.cache_read)}</td><td>$${u.cost.toFixed(2)}</td></tr>`; }).join("")}</table>`;
}
function filmCard(p) {
  const step = p.stages.find(x => x.id === p.current);
  const prog = p.status === "running" && p.progress ? ` · ${p.progress.done}/${p.progress.total} ${esc(p.progress.unit)}` : "";
  return `<a class="film" href="#/p/${p.slug}">${p.thumb ? `<img src="${file(p.slug, p.thumb, p.machine_seconds)}" alt="">` : `<div class="noimg">▶</div>`}
    <div><b>${esc(p.title)}</b><div class="row">${pill(p.status)}<span class="small muted">${esc(p.pipeline_label)}</span></div>
    <div class="segs">${p.stages.map(x => `<i class="${x.status}" title="${esc(x.label)}: ${STEP[x.status]}"></i>`).join("")}</div>
    <div class="small muted">${step ? esc(step.label) + prog : "Đã duyệt xong"}${p.eta && p.status === "running" ? ` · còn ~${dur(p.eta)}` : ""}</div></div></a>`;
}
function overview() {
  const v = $("#view");
  if (v.dataset.page !== "home") { v.dataset.page = "home"; v.innerHTML = `<div id="todo"></div><div class="kpis" id="kpis"></div><div id="films"></div><div class="panel"><h2>Token Claude, mọi phim</h2><div id="usage"></div></div>`; }
  const all = S.projects, waiting = all.filter(p => p.status === "waiting" || p.status === "failed");
  set($("#todo"), waiting.length ? `<div class="panel gate"><h2>✋ Đang chờ bạn (${waiting.length})</h2><div class="films">${waiting.map(filmCard).join("")}</div></div>` : "");
  const running = all.find(p => p.status === "running"), done = all.filter(p => p.status === "done");
  const avg = done.length ? done.reduce((a, p) => a + p.machine_seconds, 0) / done.length : 0;
  set($("#kpis"), `<div class="panel"><h2>Dây chuyền</h2><div class="kpi">${running ? "Đang chạy" : "Rảnh"}</div><div class="muted">${running ? esc(running.title) + (running.eta ? ` · còn ~${dur(running.eta)}` : "") : "Sẵn sàng nhận phim mới"}</div></div>
    <div class="panel"><h2>Chờ bạn</h2><div class="kpi num">${waiting.length}</div><div class="muted">duyệt hoặc xử lý lỗi</div></div>
    <div class="panel"><h2>Phim hoàn thành</h2><div class="kpi num">${done.length}</div><div class="muted">trên ${all.length} dự án</div></div>
    <div class="panel"><h2>Phút máy mỗi phim</h2><div class="kpi num">${avg ? dur(avg) : "–"}</div><div class="muted">trung bình phim đã xong</div></div>`);
  set($("#films"), all.length ? `<div class="panel"><h2>Tất cả phim</h2><div class="films">${all.map(filmCard).join("")}</div></div>`
    : `<div class="panel empty"><h1>Chưa có phim nào</h1><p>Bấm “Phim mới” để gõ ý tưởng, hoặc chạy thử một ví dụ (không tốn token).</p></div>`);
  set($("#usage"), usagePanel(sumUsage(all)));
}

// ---- factory floor ----------------------------------------------------------------------------
const ART = {
  book: `<path d="M-46,-8 Q-22,-20 0,-8 Q22,-20 46,-8 L46,14 Q22,2 0,14 Q-22,2 -46,14 Z" fill="#e8eeff"/><path d="M0,-8V14" stroke="#7d8cc9"/><circle cx="30" cy="-28" r="13" fill="#5aa9ff33" stroke="#ffd27a" stroke-width="4"/><path d="M39,-19l12,12" stroke="#ffd27a" stroke-width="5"/>`,
  plan: `<g stroke="#b48cff" fill="none" stroke-width="2"><path d="M-40,6 L-14,-18 L14,0 L40,-22"/></g><g fill="#8f6bff"><rect x="-49" y="-3" width="18" height="18" rx="4"/><rect x="-23" y="-27" width="18" height="18" rx="4"/><rect x="5" y="-9" width="18" height="18" rx="4"/><rect x="31" y="-31" width="18" height="18" rx="4"/></g>`,
  gear: [[-20, -2, 22], [22, -16, 17]].map(([x, y, r]) => `<g transform="translate(${x},${y})"><g class="gear"><circle r="${r}" fill="none" stroke="#c9d6ff" stroke-width="7" stroke-dasharray="6 5.4"/><circle r="${r - 5}" fill="#c9d6ff"/><circle r="${r / 3}" fill="#101634"/></g></g>`).join(""),
  shield: `<path d="M0,-38 L32,-26 V-2 Q30,18 0,32 Q-30,18 -32,-2 V-26 Z" fill="#2b6fff66" stroke="#9fd0ff" stroke-width="3"/><path d="M-14,-4l11,12 19,-24" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`,
};
const BOT = `<g class="bot"><ellipse cx="0" cy="22" rx="17" ry="20" fill="#4f7dff"/><rect x="-25" y="-34" width="50" height="40" rx="19" fill="#8fb2ff"/><rect x="-18" y="-26" width="36" height="24" rx="11" fill="#0b1030"/><circle cx="-7" cy="-14" r="4.5" fill="#7ee7ff"/><circle cx="7" cy="-14" r="4.5" fill="#7ee7ff"/></g>`;

function floorSvg() {
  const streams = ZONES.map(z => {
    const left = z.x < 600, x0 = z.x + (left ? 118 : -118), x1 = left ? 505 : 695, mid = (x0 + x1) / 2;
    const d = [-10, 0, 10].map(o => `M${x0},${z.y + o} C${mid},${z.y + o} ${mid},${262 + o} ${x1},${262 + o}`);
    // work flows into the core from the writing and building side, and out of it to rendering and checking
    return `<g class="stream" id="st-${z.id}">${d.map((p, i) => `<path id="p-${z.id}-${i}" d="${p}"/>`).join("")}${[0, 1, 2].map(i => `<circle r="4"><animateMotion dur="${1.2 + i * .35}s" repeatCount="indefinite" begin="${i * .3}s" ${z.y > 262 ? `keyPoints="1;0" keyTimes="0;1" calcMode="linear"` : ""}><mpath href="#p-${z.id}-${i}"/></animateMotion></circle>`).join("")}</g>`;
  }).join("");
  const stations = ZONES.map(z => `<g class="station" id="z-${z.id}" transform="translate(${z.x},${z.y})">
      <ellipse cy="46" rx="128" ry="48" fill="#0a0f2b"/><ellipse cy="34" rx="128" ry="48" fill="#161e45"/><ellipse class="ring" cy="34" rx="116" ry="42"/>
      <g class="art"><g transform="translate(-42,-2)">${BOT}</g><g transform="translate(42,4)">${ART[z.art]}</g></g>
      <text y="108" text-anchor="middle" font-size="17" font-weight="700">${z.name}</text><text class="sub" id="zs-${z.id}" y="128" text-anchor="middle"></text></g>`).join("");
  return `<svg id="floor" viewBox="0 0 1200 545" role="img" aria-label="Dây chuyền sản xuất phim">
    <defs><filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <radialGradient id="corefill"><stop offset="0" stop-color="#4f86ff" stop-opacity=".55"/><stop offset="1" stop-color="#4f86ff" stop-opacity="0"/></radialGradient></defs>
    ${streams}
    <g class="core" id="core"><ellipse cx="600" cy="325" rx="130" ry="46" fill="#0a0f2b"/><ellipse cx="600" cy="312" rx="130" ry="46" fill="#1a2350"/><ellipse cx="600" cy="312" rx="96" ry="32" fill="none" stroke="#5aa9ff" stroke-width="3" filter="url(#glow)"/>
      <circle cx="600" cy="262" r="112" fill="url(#corefill)"/>
      <g class="orbit"><circle cx="600" cy="262" r="86" fill="none" stroke="#5aa9ff66" stroke-dasharray="2 14" stroke-width="4"/><circle cx="686" cy="262" r="8" fill="#7ee7ff"/><circle cx="557" cy="188" r="6" fill="#b48cff"/><circle cx="557" cy="336" r="6" fill="#ffd27a"/></g>
      <circle cx="600" cy="262" r="62" fill="#0b1030" stroke="#2f5fd0" stroke-width="2"/><circle id="arc" cx="600" cy="262" r="62" fill="none" stroke="#7ee7ff" stroke-width="7" stroke-linecap="round" transform="rotate(-90 600 262)" stroke-dasharray="0 390"/>
      <text id="pct" x="600" y="266" text-anchor="middle" font-size="30" font-weight="700"></text><text id="pctsub" class="sub" x="600" y="288" text-anchor="middle"></text></g>
    ${stations}</svg>`;
}
function paintFloor(p) {
  for (const z of ZONES) {
    const st = p.stages.filter(x => z.stages.includes(x.id));
    const has = s => st.some(x => x.status === s);
    const state = has("running") ? "active" : has("failed") ? "failed" : has("waiting") ? "waiting" : st.every(x => ["done", "skipped"].includes(x.status)) ? "done" : "";
    $(`#z-${z.id}`).setAttribute("class", "station " + state);
    $(`#st-${z.id}`).setAttribute("class", "stream " + (state === "failed" || state === "waiting" ? "" : state));
    const cur = st.find(x => ["running", "failed", "waiting"].includes(x.status));
    $(`#zs-${z.id}`).textContent = cur ? `${cur.label} · ${STEP[cur.status]}` : `${st.filter(x => ["done", "skipped"].includes(x.status)).length}/${st.length} công đoạn`;
  }
  const running = p.stages.find(x => x.status === "running");
  const frac = running && p.progress && p.progress.total ? p.progress.done / p.progress.total
    : p.stages.filter(x => ["done", "skipped"].includes(x.status)).length / p.stages.length;
  $("#core").setAttribute("class", "core " + (p.status === "running" ? "active" : ""));
  $("#arc").setAttribute("stroke-dasharray", `${(frac * 389.6).toFixed(1)} 390`);
  $("#pct").textContent = Math.round(frac * 100) + "%";
  $("#pctsub").textContent = running ? running.label : STATUS[p.status][1];
}

// ---- film page --------------------------------------------------------------------------------
function filmPage() {
  const p = S.project, v = $("#view");
  if (!p) { set(v, `<div class="panel empty">Không tìm thấy phim. <a href="#/">Về trang chính</a></div>`); return; }
  if (v.dataset.page !== p.slug) {
    v.dataset.page = p.slug; v._html = null;
    v.innerHTML = `<div class="row" id="head" style="margin-bottom:14px"></div><div id="problem"></div><div id="gate"></div>
      <div class="panel">${floorSvg()}<div class="rail" id="rail"></div></div>
      <div class="two"><div class="panel" id="renderbox"><h2>Cảnh phim</h2><div id="renderhead"></div><div id="lanes"></div><div class="scenes" id="scenes"></div></div>
        <div class="panel monitor"><h2>Màn hình giám sát</h2><img id="monitor" alt="Khung mới nhất" hidden><p class="muted small" id="monitorsub"></p></div></div>
      <div id="output"></div>
      <div class="two"><div class="panel"><h2>Nhật ký</h2><pre class="log" id="log"></pre></div><div class="panel"><h2>Chi phí phim này</h2><div id="usage"></div></div></div>`;
  }
  const busy = p.status === "running" || p.status === "queued";
  head(p, busy);
  paintFloor(p);
  set($("#rail"), p.stages.map(x => {
    const time = x.status === "running" && x.started ? dur(Date.now() / 1000 - x.started) : x.seconds ? dur(x.seconds) : "";
    return `<div class="step ${x.status}"><b>${esc(x.label)}</b><div class="st">${STEP[x.status]}${time ? " · " + time : ""}</div>
      ${x.kind === "claude" ? `<span class="model ${x.model}">${x.model}</span>` : x.kind === "local" ? `<span class="model">máy này · 0 token</span>` : `<span class="small muted">✋ bạn quyết</span>`}</div>`;
  }).join(""));
  problem(p, busy);
  gate(p, busy);
  scenes(p, busy);
  output(p);
  const log = $("#log"), bottom = log.scrollHeight - log.scrollTop - log.clientHeight < 30;
  if (set(log, p.log.map(e => `<span class="${esc(e.level)}">${esc(typeof e.t === "number" ? new Date(e.t * 1000).toLocaleTimeString("vi") : e.t)}  [${esc(e.stage)}] ${esc(e.text)}</span>`).join("\n")) && bottom) log.scrollTop = log.scrollHeight;
  set($("#usage"), usagePanel(p.usage) + `<p class="small muted">Phút máy: <b>${dur(p.machine_seconds)}</b></p>`
    + p.escalations.map(e => `<p class="small" style="color:var(--warn)">⬆ ${esc(e.stage)}: nâng ${esc(e.from)} → ${esc(e.to)}</p>`).join(""));
}

function head(p, busy) {
  if (!set($("#head"), `<a class="btn sm" href="#/">← Tất cả</a><h1>${esc(p.title)}</h1>${pill(p.status)}<span class="muted small">${esc(p.pipeline_label)}</span><span class="grow"></span>
    ${p.pipeline === "town" ? `<select id="quality" style="width:auto" ${busy ? "disabled" : ""} aria-label="Chất lượng"><option value="draft">Nháp 720p</option><option value="final">Chuẩn 1080p</option></select>` : ""}
    <select id="workers" style="width:auto" ${busy ? "disabled" : ""} aria-label="Số worker">${[1, 2, 3, 4].map(n => `<option value="${n}">${n} worker</option>`).join("")}</select>
    ${busy ? `<button class="btn stop" id="stop">■ Dừng</button>` : ["idle", "failed"].includes(p.status) ? `<button class="btn primary" id="run">▶ Chạy tiếp</button>` : ""}`)) return;
  const q = $("#quality"); if (q) { q.value = p.quality; q.onchange = () => act("settings", { quality: q.value }); }
  const w = $("#workers"); w.value = p.workers; w.onchange = () => act("settings", { workers: w.value });
  $("#stop")?.addEventListener("click", () => act("stop"));
  $("#run")?.addEventListener("click", () => act("run"));
}

function problem(p, busy) {
  const bad = !busy && p.stages.find(x => x.status === "failed");
  set($("#problem"), bad ? `<div class="panel error-box"><h2 style="color:var(--bad)">⚠ Công đoạn “${esc(bad.label)}” bị lỗi</h2><pre>${esc(bad.error)}</pre><p class="small muted">Sửa nguyên nhân rồi bấm “Chạy tiếp”. Phần đã xong không làm lại.</p></div>` : "");
}

// ---- approvals: built once per gate so what you type is never overwritten ----------------------
function gate(p, busy) {
  const g = !busy && p.stages.find(x => x.status === "waiting");
  const box = $("#gate"), key = g ? `${g.id}|${p.stills.length}|${p.pitches.length}|${p.video?.t || ""}` : "";
  if (box.dataset.key === key) return;
  box.dataset.key = key; box.innerHTML = "";
  if (!g) return;
  if (g.id === "gate_script") scriptGate(box, p);
  else if (g.id === "gate_stills") stillsGate(box, p);
  else finalGate(box, p);
}

function scriptGate(box, p) {
  box.innerHTML = `<div class="panel gate"><h2>✋ Duyệt kịch bản</h2>${p.blocked ? `<pre style="color:var(--bad);white-space:pre-wrap">⚠ ${esc(p.blocked)}</pre>` : ""}<p class="muted">Chọn một ý tưởng, sửa nếu muốn. Duyệt xong mới tốn giờ dựng và render.</p>
    <div class="pitches">${p.pitches.map((x, i) => `<div class="pitch" data-i="${i}" tabindex="0"><b>${esc(x.title)}</b><p>${esc(x.logline)}</p><p class="small muted">Luật thế giới: ${esc(x.rule)}</p><p class="small muted num">${x.script.split(/\s+/).length} từ</p></div>`).join("")}</div>
    <label for="g-title">Tên phim</label><input id="g-title"><label for="g-script">Lời đọc (mỗi dòng một câu)</label><textarea id="g-script" rows="12"></textarea>
    <label for="g-note">Chưa ưng? Ghi ý muốn đổi</label><textarea id="g-note" rows="2"></textarea>
    <div class="row" style="margin-top:12px"><button class="btn go" id="ok">✔ Duyệt & sản xuất</button><button class="btn" id="again">↻ Đề xuất lại</button></div></div>`;
  const choose = i => {
    const x = p.pitches[i]; if (!x) return;
    $$(".pitch", box).forEach(el => el.classList.toggle("on", +el.dataset.i === i));
    $("#g-title", box).value = x.title; $("#g-script", box).value = x.script;
  };
  $$(".pitch", box).forEach(el => { el.onclick = () => choose(+el.dataset.i); el.onkeydown = e => e.key === "Enter" && choose(+el.dataset.i); });
  choose(0);
  if (!p.pitches.length || p.blocked) {
    $("#g-script", box).value = p.script.split("\n").filter(l => !l.startsWith("#")).join("\n");
    $("#g-title", box).value = p.title;
  }
  $("#ok", box).onclick = () => act("approve", { gate: "gate_script", title: $("#g-title", box).value, script: $("#g-script", box).value });
  $("#again", box).onclick = () => act("revise", { gate: "gate_script", note: $("#g-note", box).value });
}

function stillsGate(box, p) {
  const left = p.review?.remaining || [];
  const frames = p.scenes.reduce((a, s) => a + s.total, 0);
  const rate = p.pipeline === "town" ? (p.quality === "draft" ? 1 : 3.4) : 2;
  box.innerHTML = `<div class="panel gate"><h2>✋ Duyệt hình từng cảnh</h2>
    <p class="muted">Bấm vào ảnh để ghi chú cảnh đó. ${frames ? `Render ${frames} khung, ước khoảng ${dur(frames * rate / Math.min(p.workers, 2))}.` : ""}</p>
    ${left.length ? `<p class="small" style="color:var(--warn)">Claude còn lưu ý: ${left.map(esc).join("; ")}</p>` : ""}
    <div class="stills">${p.stills.map(s => `<figure data-id="${esc(s.id)}"><img loading="lazy" src="${file(p.slug, s.file, p.stages.find(x => x.id === "review").seconds)}" alt=""><figcaption>#${esc(s.id)} ${esc(s.desc)}</figcaption></figure>`).join("")}</div>
    <label for="g-note">Cần sửa gì?</label><textarea id="g-note" rows="3"></textarea>
    <div class="row" style="margin-top:12px"><button class="btn go" id="ok">✔ Duyệt & render</button><button class="btn" id="again">✎ Yêu cầu sửa</button></div></div>`;
  $$("figure", box).forEach(f => f.onclick = () => { const t = $("#g-note", box); t.value += (t.value ? "\n" : "") + `Cảnh ${f.dataset.id}: `; t.focus(); });
  $("#ok", box).onclick = () => act("approve", { gate: "gate_stills" });
  $("#again", box).onclick = () => act("revise", { gate: "gate_stills", note: $("#g-note", box).value });
}

function finalGate(box, p) {
  const checks = ["Tôi đã xem hết video và nghe bằng tai nghe", "Nhạc và âm thanh tôi được phép đăng", "Tôi sẽ dán dòng credit vào mô tả",
    `Khi upload tôi khai đúng “Made for kids” (gợi ý: ${p.publish?.made_for_kids ? "CÓ" : "KHÔNG"}) và xem mục khai báo AI`];
  box.innerHTML = `<div class="panel gate"><h2>✋ Duyệt video cuối</h2><p class="muted">Video ở ngay bên dưới phần dây chuyền, mục “Thành phẩm”.</p>
    ${p.policy ? `<p class="small" style="color:var(--good, #00a888)">✔ Đã qua kiểm chính sách kiếm tiền</p>` : `<p class="small" style="color:var(--warn)">⚠ Phim này chưa qua kiểm chính sách kiếm tiền (ví dụ, phim nạp vào hoặc làm trước khi có luật)</p>`}
    ${checks.map(c => `<label class="check"><input type="checkbox">${c}</label>`).join("")}
    <label for="g-note">Cần sửa gì?</label><textarea id="g-note" rows="2"></textarea>
    <div class="row" style="margin-top:12px"><button class="btn go" id="ok" disabled>✔ Duyệt video</button><button class="btn" id="again">✎ Yêu cầu sửa</button><a class="btn" href="#output">▼ Xem video</a></div></div>`;
  $$("input[type=checkbox]", box).forEach(c => c.onchange = () => $("#ok", box).disabled = !$$("input[type=checkbox]", box).every(x => x.checked));
  $("a[href='#output']", box).onclick = e => { e.preventDefault(); $("#output").scrollIntoView({ behavior: "smooth" }); };
  $("#ok", box).onclick = () => act("approve", { gate: "gate_final" });
  $("#again", box).onclick = () => act("revise", { gate: "gate_final", note: $("#g-note", box).value });
}

// ---- scenes -------------------------------------------------------------------------------------
function scenes(p, busy) {
  const done = p.scenes.reduce((a, s) => a + s.done, 0), total = p.scenes.reduce((a, s) => a + s.total, 0);
  set($("#renderhead"), total ? `<div class="row small"><b class="num">${done} / ${total} khung</b><span class="muted">${p.scenes.filter(s => s.state === "done").length}/${p.scenes.length} cảnh xong</span>
      ${p.live.rate ? `<span class="muted num">${p.live.rate} khung/giây</span><span class="muted">còn ~${dur(p.live.eta)}</span>` : ""}<span class="grow"></span>
      ${!busy && !p.imported && done ? `<button class="btn sm" id="redo" ${picked.size ? "" : "disabled"}>↻ Render lại cảnh đã chọn (${picked.size})</button><button class="btn sm" id="all">↻ Render lại tất cả</button>` : ""}</div>
      <div class="bigbar"><span style="width:${100 * done / total}%"></span></div>` : `<p class="muted">Danh sách cảnh hiện ra sau công đoạn “Ảnh thử”.</p>`);
  const redo = $("#redo"); if (redo) redo.onclick = async () => {
    if (!confirm(`Xóa khung đã render của ${picked.size} cảnh và render lại?`)) return;
    await act("redo", { scenes: [...picked] }); picked.clear();
  };
  const all = $("#all"); if (all) all.onclick = () => confirm("Chạy lại từ bước Render? Khung còn đúng được giữ; video cũ được đổi tên, không xóa.") && act("rerender");
  const running = p.stages.find(x => x.status === "running")?.id === "render";
  set($("#lanes"), running ? (p.live.workers || []).map(w => `<div class="lane ${w.alive ? "alive" : ""}"><b>Worker ${w.id}</b><div class="wire"></div><span class="muted">${w.scene != null ? "cảnh " + esc(w.scene) : "xong"}</span></div>`).join("") : "");
  const grid = $("#scenes"), ids = p.scenes.map(s => String(s.id)).join();
  if (grid.dataset.ids !== ids) {
    grid.dataset.ids = ids;
    grid.innerHTML = p.scenes.map(s => `<button class="scene" data-id="${esc(s.id)}"><b>#${esc(s.id)}</b> <span class="small muted num">${s.t0.toFixed(1)}s</span><div class="d">${esc(s.desc)}</div><div class="bar"><span></span></div><div class="small muted num st"></div></button>`).join("");
    $$(".scene", grid).forEach(el => el.onclick = () => { picked.has(el.dataset.id) ? picked.delete(el.dataset.id) : picked.add(el.dataset.id); render(); });
  }
  const label = { done: "✔ xong", rendering: "⚙ đang render", partial: "⏸ dở", waiting: "chờ" };
  $$(".scene", grid).forEach((el, i) => {
    const s = p.scenes[i];
    el.className = `scene ${s.state}${picked.has(el.dataset.id) ? " sel" : ""}`;
    $(".bar span", el).style.width = 100 * s.done / s.total + "%";
    $(".st", el).textContent = `${label[s.state]} ${s.done}/${s.total}${s.worker ? " · W" + s.worker : ""}`;
  });
  const img = $("#monitor");
  if (p.latest) {
    const src = file(p.slug, p.latest.f, p.latest.frame);
    if (img.getAttribute("src") !== src) img.src = src;
    img.hidden = false; $("#monitorsub").textContent = `Cảnh ${p.latest.scene}, khung ${p.latest.frame}`;
  } else { img.hidden = true; $("#monitorsub").textContent = "Chưa có khung nào được render."; }
}

function output(p) {
  const box = $("#output"), pub = p.publish, key = p.video ? `${p.video.t}|${pub?.title || ""}|${p.approved?.t || ""}` : "";
  if (box.dataset.key === key) return;
  box.dataset.key = key;
  if (!p.video) { box.innerHTML = ""; return; }
  const text = pub ? `${pub.title}\n\n${pub.description}\n\n${(pub.hashtags || []).join(" ")}\n\n${p.credits}${pub.ai_disclosure ? `\n\n${pub.ai_disclosure}` : ""}` : p.credits;
  box.innerHTML = `<div class="panel"><h2>Thành phẩm ${p.approved ? "· ✔ đã duyệt" : ""}</h2><div class="two">
    <div><video controls preload="metadata" src="${file(p.slug, p.video.file, p.video.t)}"></video>
      <p class="small muted num">${p.video.w}×${p.video.h} · ${p.video.duration}s · ${p.video.mb} MB<br>${esc(p.folder)}</p></div>
    <div><label for="pubtext">Nội dung đăng</label><textarea id="pubtext" rows="12" readonly></textarea><button class="btn sm" id="copy">Sao chép</button></div></div></div>`;
  $("#pubtext", box).value = text;
  $("#copy", box).onclick = () => navigator.clipboard.writeText(text).then(() => toast("Đã sao chép"));
}

// ---- new film -------------------------------------------------------------------------------------
$("#new").onclick = () => {
  const d = $("#dlg"), ex = S?.examples || {};
  d.innerHTML = `<h1>Phim mới</h1>
    <label>Quy trình</label><div class="seg"><label><input type="radio" name="pl" value="town" checked>Town 9:16<br><span class="small muted">“In this town…”, cắt nhanh, phụ đề từng từ</span></label>
      <label><input type="radio" name="pl" value="classic">Cổ điển 3:4<br><span class="small muted">Nhân vật RobloxRig, giọng Chatterbox</span></label></div>
    <label for="n-ex">Nguồn</label><select id="n-ex"></select>
    <div id="n-own"><label for="n-idea">Ý tưởng (để trống: Claude tự nghĩ)</label><textarea id="n-idea" placeholder="Ví dụ: thị trấn mà ai nói dối thì giày phát sáng"></textarea>
      <label for="n-sec">Độ dài (giây)</label><input id="n-sec" type="number" value="150" min="10" max="175"></div>
    <div class="row"><div class="grow"><label for="n-q">Chất lượng</label><select id="n-q"><option value="draft">Nháp 720p (nhanh)</option><option value="final">Chuẩn 1080p</option></select></div>
      <div class="grow"><label for="n-w">Worker render</label><select id="n-w"><option>1</option><option selected>2</option><option>3</option><option>4</option></select></div></div>
    <p class="small muted" id="n-est"></p>
    <div class="row" style="justify-content:flex-end;margin-top:14px"><button class="btn" id="n-no">Đóng</button><button class="btn primary" id="n-ok">Bắt đầu</button></div>`;
  const pl = () => $("input[name=pl]:checked", d).value;
  const update = () => {
    const own = !$("#n-ex", d).value;
    $("#n-own", d).hidden = !own;
    $("#n-q", d).disabled = pl() === "classic";
    const sec = +$("#n-sec", d).value || 150, per = $("#n-q", d).value === "draft" ? 1 : 3.4;
    $("#n-est", d).textContent = pl() === "town" && own ? `Render ước khoảng ${dur(sec * 30 * per)} với 1 worker (đo trên máy này). Ý tưởng và dựng cảnh dùng gói Claude của bạn.` : own ? "Ý tưởng và dựng cảnh dùng gói Claude của bạn." : "Ví dụ có sẵn kịch bản và cảnh: không tốn token.";
  };
  const fill = () => { $("#n-ex", d).innerHTML = `<option value="">Ý tưởng của tôi</option>` + Object.entries(ex[pl()] || {}).map(([k, v]) => `<option value="${k}">Ví dụ: ${esc(v)}</option>`).join(""); update(); };
  $$("input[name=pl]", d).forEach(r => r.onchange = fill);
  ["#n-ex", "#n-q", "#n-sec"].forEach(s => $(s, d).oninput = update);
  $("#n-no", d).onclick = () => d.close();
  $("#n-ok", d).onclick = async () => {
    $("#n-ok", d).disabled = true;
    try {
      const r = await post("/api/projects", { pipeline: pl(), example: $("#n-ex", d).value, idea: $("#n-idea", d).value, seconds: $("#n-sec", d).value, quality: $("#n-q", d).value, workers: $("#n-w", d).value });
      d.close(); location.hash = `#/p/${r.slug}`;
    } finally { $("#n-ok", d).disabled = false; }
  };
  fill(); d.showModal();
};

route();
