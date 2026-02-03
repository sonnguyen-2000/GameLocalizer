const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("api", {
  onStatus: (cb) => ipcRenderer.on("boot-status", (_e, msg) => cb(msg)),
});
