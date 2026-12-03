window.JarvisPlugins = {
  mountAll(bridge, container) {
    bridge.getPlugins((pluginsJson) => {
      const plugins = JSON.parse(pluginsJson);
      container.innerHTML = "";
      plugins.forEach((plugin) => {
        const card = document.createElement("div");
        card.className = "plugin-card";
        card.id = `plugin-${plugin.id}`;
        card.innerHTML = plugin.html;
        container.appendChild(card);

        if (plugin.js) {
          const fn = new Function("bridge", "root", plugin.js);
          fn(bridge, card);
        }
      });
    });
  }
};