(() => {
  const palettes = {
    shadow: ["#ef1738","#ff7184","#8f071e","#38202a"],
    naruto: ["#ff7817","#ffb347","#c94305","#7a3512"],
    "black-clover": ["#f01836","#ff526c","#8d071e","#51202c"],
    bleach: ["#65c8ff","#9bdfff","#1b6ca7","#2c4565"],
    tensura: ["#58e5d0","#8ffff0","#138c85","#1d655f"],
    "jailer-2": ["#d6a84f","#f0d18a","#896324","#5e4a25"],
    avengers: ["#65a9ff","#a9ceff","#245aa5","#354d7b"],
    "spider-verse": ["#e84dcb","#ff9ae9","#8d2bb5","#59336c"],
    "spider-brand-new-day": ["#e52c43","#ff7184","#174b91","#354d7b"],
    itachi: ["#d51f3b","#ff718b","#7d102c","#552033"],
    "boruto-roast": ["#b7a1ff","#d8caff","#7054c7","#43345f"],
    "life-cycle": ["#b8a5c9","#dfd0ed","#776487","#4b4056"],
    "hunter-x-hunter": ["#72df9b","#a8f5bf","#278c58","#285b3e"],
    "thalapathy-vijay": ["#e7c46a","#ffe5a0","#9d7228","#65502a"],
    "kgf-rocky": ["#d9a45b","#f0c98d","#89521f","#654323"],
    pushpa: ["#d9783c","#f2a878","#8e3e1b","#663b26"],
    kantara: ["#d9a84f","#f1d18a","#896324","#5e4a25"],
    minecraft: ["#73d477","#b3e878","#278c58","#285b3e"],
    "berserk-guts": ["#a92d3d","#d85a6b","#601522","#51202b"]
  };
  try {
    const selected = localStorage.getItem("identityHubTheme");
    const theme = Object.prototype.hasOwnProperty.call(palettes, selected) ? selected : "shadow";
    const [accent, bright, deep, line] = palettes[theme];
    const body = document.body;
    if (!body) return;
    body.dataset.theme = theme;
    body.style.setProperty("--world-accent", accent);
    body.style.setProperty("--world-bright", bright);
    body.style.setProperty("--world-deep", deep);
    body.style.setProperty("--world-line", line);
    body.style.setProperty("--red", accent);
    body.style.setProperty("--red2", deep);
    body.style.setProperty("--green", accent);
    body.style.setProperty("--lime", bright);
    body.style.setProperty("--line", line);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", deep);
  } catch {}
})();