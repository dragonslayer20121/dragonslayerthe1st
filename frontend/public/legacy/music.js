(() => {
  const button = document.querySelector("#musicToggle, #siteMusicToggle");
  if (!button) return;

  const preferenceKey = "dragonslayerAmbientMusic";
  const volumeKey = "dragonslayerAmbientVolume";
  let volume = 0.35;
  let context = null;
  let master = null;
  let oscillators = [];
  let lfo = null;
  let lfoGain = null;
  let isOn = false;

  try {
    const saved = Number(localStorage.getItem(volumeKey));
    if (Number.isFinite(saved) && saved >= 0 && saved <= 1) volume = saved;
  } catch {}

  const label = (on, message) => {
    button.setAttribute("aria-pressed", String(on));
    button.textContent = button.id === "musicToggle"
      ? (message || (on ? "MUSIC: ON" : "MUSIC: OFF"))
      : (message || (on ? "♫ MUSIC: ON" : "♫ MUSIC: OFF"));
  };

  const volumeWrap = document.createElement("label");
  volumeWrap.id = "dragonslayerMusicVolume";
  volumeWrap.innerHTML = '<span>VOLUME</span><input type="range" min="0" max="100" value="' + Math.round(volume * 100) + '" aria-label="Music volume">';
  Object.assign(volumeWrap.style, {
    display: "flex", alignItems: "center", gap: "8px", padding: "5px 9px",
    color: "#cbbdc8", font: "700 10px/1.2 system-ui,sans-serif", letterSpacing: ".08em"
  });
  const slider = volumeWrap.querySelector("input");
  Object.assign(slider.style, { width: "100%", minWidth: "70px", accentColor: "#ef3753", cursor: "pointer" });
  button.insertAdjacentElement("afterend", volumeWrap);

  function stopNodes() {
    oscillators.forEach(node => { try { node.stop(); } catch {} });
    if (lfo) { try { lfo.stop(); } catch {} }
    oscillators = [];
    lfo = null;
    lfoGain = null;
    if (master) { try { master.disconnect(); } catch {} }
    master = null;
    isOn = false;
    label(false);
  }

  async function startMusic() {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      label(false, "AUDIO NOT SUPPORTED");
      return;
    }
    try {
      if (!context || context.state === "closed") context = new AudioContextClass();
      await context.resume();
      if (isOn) return;

      master = context.createGain();
      master.gain.setValueAtTime(0, context.currentTime);
      master.gain.linearRampToValueAtTime(volume, context.currentTime + 2.5);

      const filter = context.createBiquadFilter();
      filter.type = "lowpass";
      filter.frequency.value = 720;
      filter.Q.value = 0.45;
      filter.connect(master);
      master.connect(context.destination);

      // Original, lightweight ambient pad — no external audio file required.
      const notes = [
        { frequency: 65.41, gain: 0.22, type: "sine" },
        { frequency: 130.81, gain: 0.12, type: "triangle" },
        { frequency: 164.81, gain: 0.075, type: "sine" },
        { frequency: 196.00, gain: 0.055, type: "sine" },
        { frequency: 246.94, gain: 0.025, type: "sine" }
      ];
      notes.forEach(note => {
        const oscillator = context.createOscillator();
        const voiceGain = context.createGain();
        oscillator.type = note.type;
        oscillator.frequency.value = note.frequency;
        voiceGain.gain.value = note.gain;
        oscillator.connect(voiceGain);
        voiceGain.connect(filter);
        oscillator.start();
        oscillators.push(oscillator);
      });

      lfo = context.createOscillator();
      lfoGain = context.createGain();
      lfo.frequency.value = 0.075;
      lfoGain.gain.value = 95;
      lfo.connect(lfoGain);
      lfoGain.connect(filter.frequency);
      lfo.start();

      isOn = true;
      label(true);
      try { localStorage.setItem(preferenceKey, "on"); } catch {}
    } catch (error) {
      console.error("Dragonslayer ambient audio could not start:", error);
      label(false, "TAP TO RESUME");
    }
  }

  function stopMusic() {
    if (master && context) {
      try {
        master.gain.cancelScheduledValues(context.currentTime);
        master.gain.setTargetAtTime(0, context.currentTime, 0.18);
      } catch {}
      window.setTimeout(stopNodes, 650);
    } else {
      stopNodes();
    }
    try { localStorage.setItem(preferenceKey, "off"); } catch {}
  }

  slider.addEventListener("input", () => {
    volume = Number(slider.value) / 100;
    if (master && context) master.gain.setTargetAtTime(volume, context.currentTime, 0.12);
    try { localStorage.setItem(volumeKey, String(volume)); } catch {}
  });

  document.addEventListener("click", event => {
    const clicked = event.target.closest("#musicToggle, #siteMusicToggle");
    if (clicked !== button) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (isOn) stopMusic();
    else startMusic();
  }, true);

  // If music was enabled before navigating to another legacy page, resume on
  // the next deliberate interaction so browsers' autoplay rules are respected.
  document.addEventListener("pointerdown", () => {
    try {
      if (!isOn && localStorage.getItem(preferenceKey) === "on") startMusic();
    } catch {}
  }, { once: true, capture: true });

  document.addEventListener("keydown", () => {
    try {
      if (!isOn && localStorage.getItem(preferenceKey) === "on") startMusic();
    } catch {}
  }, { once: true, capture: true });

  try {
    if (localStorage.getItem(preferenceKey) === "on") label(false, "TAP TO RESUME");
  } catch {}
})();
