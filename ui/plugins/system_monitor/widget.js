function refreshStats() {
  bridge.getSystemSnapshot((res) => {
    const data = JSON.parse(res);
    root.querySelector("#sysCpu").textContent = `CPU: ${data.cpu_percent}%`;
    root.querySelector("#sysRam").textContent = `RAM: ${data.ram_used_gb} / ${data.ram_total_gb} GB`;
  });
}
refreshStats();
setInterval(refreshStats, 3000);