(() => {
  const button = document.querySelector("#musicToggle, #siteMusicToggle");
  if (!button) return;

  const preferenceKey = "dragonslayerAmbientMusic";
  const volumeKey = "dragonslayerAmbientVolume";
  const audio = new Audio("assets/dragonslayer-dark-ambient.mp3");
  audio.loop = true;
  audio.preload = "auto";
  audio.volume = 0.35;

  try {
    const savedVolume = Number(localStorage.getItem(volumeKey));
    if (Number.isFinite(savedVolume) && savedVolume >= 0 && savedVolume <= 1) audio.volume = savedVolume;
  } catch {}

  const label = on => {
    button.setAttribute("aria-pressed", String(on));
    button.textContent = button.id === "musicToggle" ? (on ? "MUSIC: ON" : "MUSIC: OFF") : (on ? "♫ MUSIC: ON" : "♫ MUSIC: OFF");
  };

  const volumeWrap = document.createElement("label");
  volumeWrap.id = "dragonslayerMusicVolume";
  volumeWrap.innerHTML = '<span>VOLUME</span><input type="range" min="0" max="100" value="' + Math.round(audio.volume * 100) + '" aria-label="Music volume">';
  Object.assign(volumeWrap.style, {
    display: "flex", alignItems: "center", gap: "8px", padding: "5px 9px",
    color: "#cbbdc8", font: "700 10px/1.2 system-ui,sans-serif", letterSpacing: ".08em"
  });
  const slider = volumeWrap.querySelector("input");
  Object.assign(slider.style, { width: "100%", minWidth: "70px", accentColor: "#ef3753", cursor: "pointer" });
  button.insertAdjacentElement("afterend", volumeWrap);

  slider.addEventListener("input", () => {
    audio.volume = Number(slider.value) / 100;
    try { localStorage.setItem(volumeKey, String(audio.volume)); } catch {}
  });

  async function startMusic() {
    try {
      await audio.play();
      label(true);
      try { localStorage.setItem(preferenceKey, "on"); } catch {}
    } catch (error) {
      label(false);
      button.textContent = button.id === "musicToggle" ? "TRACK NOT FOUND" : "♫ TRACK NOT FOUND";
      console.error("Dragonslayer music could not start:", error);
    }
  }

  function stopMusic() {
    audio.pause();
    label(false);
    try { localStorage.setItem(preferenceKey, "off"); } catch {}
  }

  // Capture the click before any legacy synthesized-music handlers can run.
  document.addEventListener("click", event => {
    const clicked = event.target.closest("#musicToggle, #siteMusicToggle");
    if (clicked !== button) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (!audio.paused) stopMusic();
    else startMusic();
  }, true);

  audio.addEventListener("play", () => label(true));
  audio.addEventListener("pause", () => label(false));
  audio.addEventListener("error", () => {
    button.textContent = button.id === "musicToggle" ? "TRACK FILE MISSING" : "♫ TRACK FILE MISSING";
  });

  // A saved preference resumes on the next page when the browser permits it.
  try {
    if (localStorage.getItem(preferenceKey) === "on") {
      startMusic().catch(() => {});
    }
  } catch {}
})();