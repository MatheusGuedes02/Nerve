const island = document.getElementById("island");
const statusLabel = document.getElementById("statusLabel");
const assistantText = document.getElementById("assistantText");
const canvas = document.getElementById("spectrumCanvas");
const ctx = canvas.getContext("2d");

let currentAccent = "#E50914";
let spectrumBands = new Array(20).fill(0.08);

function drawSpectrum() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const barWidth = 4;
  const gap = 3;
  const startX = (canvas.width - spectrumBands.length * (barWidth + gap)) / 2;

  spectrumBands.forEach((amp, i) => {
    const height = Math.max(3, amp * (canvas.height - 4));
    const x = startX + i * (barWidth + gap);
    const y = (canvas.height - height) / 2;
    ctx.fillStyle = currentAccent;
    ctx.beginPath();
    ctx.roundRect(x, y, barWidth, height, 2);
    ctx.fill();
  });
  requestAnimationFrame(drawSpectrum);
}
drawSpectrum();

function applyTheme(bg, accent) {
  currentAccent = accent;
  document.documentElement.style.setProperty("--bg-color", bg);
  document.documentElement.style.setProperty("--accent-color", accent);
}

new QWebChannel(qt.webChannelTransport, (channel) => {
  const bridge = channel.objects.jarvisBridge;

  bridge.getSettings((jsonStr) => {
    const cfg = JSON.parse(jsonStr);
    applyTheme(cfg.theme_bg, cfg.theme_accent);
    document.getElementById("cfgApiKey").value = cfg.gemini_api_key;
    document.getElementById("cfgWakeWord").value = cfg.wake_word;
    document.getElementById("cfgVault").value = cfg.obsidian_vault_path;
    document.getElementById("cfgBg").value = cfg.theme_bg;
    document.getElementById("cfgAccent").value = cfg.theme_accent;
  });

  window.JarvisPlugins.mountAll(bridge, document.getElementById("pluginsContainer"));

  bridge.stateChanged.connect((state, message) => {
    island.className = `island state-${state.toLowerCase()}`;
    statusLabel.textContent = state;
    if (message) assistantText.textContent = message;
    if (state !== "IDLE") island.classList.add("expanded");
    else island.classList.remove("expanded");
  });

  bridge.spectrumUpdated.connect((bandsJson) => {
    spectrumBands = JSON.parse(bandsJson);
  });

  bridge.themeUpdated.connect((bg, accent) => applyTheme(bg, accent));

  bridge.confirmationRequested.connect((desc) => {
    island.classList.add("expanded");
    document.getElementById("confirmMsg").textContent = desc;
    document.getElementById("confirmCard").classList.remove("hidden");
  });

  document.getElementById("confirmYes").onclick = () => {
    document.getElementById("confirmCard").classList.add("hidden");
    bridge.resolveConfirmation(true);
  };
  document.getElementById("confirmNo").onclick = () => {
    document.getElementById("confirmCard").classList.add("hidden");
    bridge.resolveConfirmation(false);
  };

  document.getElementById("micBtn").onclick = () => bridge.toggleMic();
  document.getElementById("sendBtn").onclick = () => {
    const input = document.getElementById("cmdInput");
    bridge.sendCommand(input.value);
    input.value = "";
  };

  const settingsPanel = document.getElementById("settingsPanel");
  const islandBody = document.querySelector(".island-body");

  document.getElementById("settingsBtn").onclick = () => {
    island.classList.add("expanded");
    islandBody.classList.add("hidden");
    settingsPanel.classList.remove("hidden");
  };
  document.getElementById("closeSettingsBtn").onclick = () => {
    settingsPanel.classList.add("hidden");
    islandBody.classList.remove("hidden");
  };
  document.getElementById("saveSettingsBtn").onclick = () => {
    bridge.saveSettings(JSON.stringify({
      gemini_api_key: document.getElementById("cfgApiKey").value,
      wake_word: document.getElementById("cfgWakeWord").value,
      obsidian_vault_path: document.getElementById("cfgVault").value,
      theme_bg: document.getElementById("cfgBg").value,
      theme_accent: document.getElementById("cfgAccent").value,
    }));
    settingsPanel.classList.add("hidden");
    islandBody.classList.remove("hidden");
  };
});