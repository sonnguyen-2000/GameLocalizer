const { app, BrowserWindow } = require("electron");
const path = require("path");
const { spawn } = require("child_process");
const http = require("http");
const net = require("net");
const fs = require("fs");
const os = require("os");

let backendProc = null;

const HOST = "127.0.0.1";
const PORT = 5000;
const BASE_URL = `http://${HOST}:${PORT}`;

function isDev() {
  return !app.isPackaged;
}

function backendExePath() {
  // DEV: GameLocalizer/dist/backend.exe
  if (isDev()) return path.join(__dirname, "..", "dist", "backend.exe");
  // PROD: resources/backend.exe
  return path.join(process.resourcesPath, "backend.exe");
}

function getFreePort(host) {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.unref();
    srv.on("error", reject);
    srv.listen(0, host, () => {
      const { port } = srv.address();
      srv.close(() => resolve(port));
    });
  });
}

function waitHealth(timeoutMs = 25000) {
  const url = `${BASE_URL}/health`;
  const start = Date.now();

  return new Promise((resolve, reject) => {
    const tick = () => {
      const req = http.get(url, (res) => {
        res.resume();
        if (res.statusCode === 200) return resolve(true);
        if (Date.now() - start > timeoutMs) return reject(new Error("health timeout"));
        setTimeout(tick, 250);
      });
      req.on("error", () => {
        if (Date.now() - start > timeoutMs) return reject(new Error("health timeout"));
        setTimeout(tick, 250);
      });
    };
    tick();
  });
}

async function createWindows() {
  const splash = new BrowserWindow({
    width: 520,
    height: 280,
    resizable: false,
    frame: false,
    show: true,
    webPreferences: { preload: path.join(__dirname, "preload.js") },
  });

  const sendStatus = (msg) => {
    try { splash.webContents.send("boot-status", msg); } catch {}
  };

  await splash.loadFile(path.join(__dirname, "loading.html"));
  sendStatus("Boot…");

  // ✅ tạo log file chắc chắn
  const logPath = path.join(os.tmpdir(), "gamelocalizer-backend.log");
  try {
    fs.writeFileSync(logPath, "", { flag: "a" }); // touch
  } catch (e) {
    sendStatus("Cannot create log file in TEMP.");
    return;
  }
  sendStatus(`Log: ${logPath}`);

  // ✅ chọn port trống
  sendStatus("Choosing free port…");
  sendStatus(`Using port ${PORT}…`);

  // ✅ xác nhận backend.exe tồn tại
  const exe = backendExePath();
  if (!fs.existsSync(exe)) {
    sendStatus(`Missing backend.exe: ${exe}`);
    return;
  }
  sendStatus(`Found backend.exe`);

  // ✅ spawn backend với cwd về ROOT project
  const projectRoot = path.join(__dirname, "..");
  const out = fs.openSync(logPath, "a");
  const err = fs.openSync(logPath, "a");

  sendStatus("Launching backend.exe…");
  backendProc = spawn(exe, [], {
  cwd: projectRoot,
  env: { ...process.env, APP_HOST: HOST, APP_PORT: String(PORT) },
  windowsHide: true,
  stdio: ["ignore", out, err],
});

  // ✅ bắt lỗi spawn (sai quyền/AV/chặn exe)
  backendProc.on("error", (e) => {
    sendStatus(`Spawn error: ${e.message}`);
  });

  backendProc.on("exit", (code) => {
    sendStatus(`Backend exited (${code}). See log.`);
  });

  // ✅ chờ health
  sendStatus("Waiting /health…");
  try {
    await waitHealth(25000);
  } catch {
    sendStatus("Backend timeout. Open log file.");
    return;
  }

  // ✅ mở cửa sổ chính
  sendStatus("Opening app…");
  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    show: false,
  });

  await win.loadURL(`${BASE_URL}/`);
  win.once("ready-to-show", () => {
    splash.close();
    win.show();
  });
}

app.whenReady().then(() => {
  createWindows().catch((e) => {
    // nếu lỗi async mà không hiện
    console.error(e);
  });
});

app.on("before-quit", () => {
  if (backendProc && !backendProc.killed) {
    try { backendProc.kill(); } catch {}
  }
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
