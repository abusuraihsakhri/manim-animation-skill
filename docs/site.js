const examples = [
  {
    name: "Tangent slopes",
    file: "slopes",
    description: "Three tangents to a parabola have slopes of minus four, zero and four."
  },
  {
    name: "Subspace projection",
    file: "projection",
    description: "Each point moves to its nearest position on the line. Coral segments show the residuals."
  }
];

const player = document.querySelector(".player");
const video = player.querySelector("video");
const play = player.querySelector(".play");
const seek = player.querySelector("input");
const clock = player.querySelector(".clock");
const full = player.querySelector(".full");
const chooser = document.querySelector(".switch");
const label = document.querySelector(".clip-label");
let current = 0;

function formatTime(seconds) {
  const whole = Math.floor(seconds);
  return Math.floor(whole / 60) + ":" + String(whole % 60).padStart(2, "0");
}

function updateTime() {
  const duration = Number.isFinite(video.duration) ? video.duration : 0;
  seek.disabled = duration === 0;
  seek.value = duration ? video.currentTime / duration * 1000 : 0;
  const total = formatTime(Math.round(duration));
  const elapsed = video.ended ? total : formatTime(video.currentTime);
  clock.textContent = elapsed + " / " + total;
  seek.setAttribute("aria-valuetext", elapsed + " of " + total);
}

function updatePlayButton() {
  const active = !video.paused && !video.ended;
  play.setAttribute("aria-label", active ? "Pause example" : "Play example");
  play.querySelector("use").setAttribute("href", active ? "#pause" : "#play");
}

async function togglePlay() {
  if (!video.paused) {
    video.pause();
    return;
  }
  try {
    await video.play();
  } catch (error) {
    if (error.name !== "AbortError") {
      video.controls = true;
      player.querySelector(".controls").hidden = true;
      document.querySelector("#status").textContent = "Use the video controls to play this example.";
    }
  }
}

function changeExample(step) {
  video.pause();
  current = (current + step + examples.length) % examples.length;
  const next = examples[current];
  label.querySelector("strong").textContent = next.name;
  label.querySelector(".count").textContent = (current + 1) + " / " + examples.length;
  video.setAttribute("aria-label", next.description);
  video.poster = "assets/" + next.file + ".jpg";
  video.src = "assets/" + next.file + ".mp4";
  video.load();
  updatePlayButton();
  updateTime();
}

video.controls = false;
player.classList.add("enhanced");
player.querySelector(".controls").hidden = false;
chooser.hidden = false;
chooser.firstElementChild.addEventListener("click", () => changeExample(-1));
chooser.lastElementChild.addEventListener("click", () => changeExample(1));
play.addEventListener("click", togglePlay);
video.addEventListener("click", () => {
  if (!video.controls) togglePlay();
});
for (const event of ["play", "pause", "ended"]) video.addEventListener(event, updatePlayButton);
for (const event of ["loadedmetadata", "timeupdate", "durationchange"]) video.addEventListener(event, updateTime);
seek.addEventListener("input", () => {
  video.currentTime = video.duration * Number(seek.value) / 1000;
});
updateTime();

full.hidden = !document.fullscreenEnabled && !video.webkitEnterFullscreen;
full.addEventListener("click", async () => {
  if (document.fullscreenElement) await document.exitFullscreen();
  else if (document.fullscreenEnabled) await player.requestFullscreen();
  else video.webkitEnterFullscreen();
});
document.addEventListener("fullscreenchange", () => {
  full.setAttribute("aria-label", document.fullscreenElement ? "Exit fullscreen" : "Enter fullscreen");
});

// Keep the sections available as ordinary links when dialogs aren't supported.
if (typeof HTMLDialogElement !== "undefined") {
  for (const link of document.querySelectorAll("nav a[href^='#']")) {
    const section = document.querySelector(link.hash);
    const panel = document.createElement("dialog");
    panel.setAttribute("aria-labelledby", section.getAttribute("aria-labelledby"));
    const close = document.createElement("button");
    close.className = "panel-close";
    close.setAttribute("aria-label", "Close " + link.textContent);
    close.textContent = "×";
    close.addEventListener("click", () => panel.close());
    section.before(panel);
    panel.append(close, section);
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", event => {
      event.preventDefault();
      panel.showModal();
    });
    if (location.hash === link.hash) panel.showModal();
    panel.addEventListener("close", () => {
      if (location.hash === link.hash) history.replaceState(null, "", location.pathname + location.search);
    });
  }
}

for (const button of document.querySelectorAll("[data-copy]")) {
  const source = document.getElementById(button.dataset.copy);
  const caption = button.querySelector("span");
  const original = caption.textContent;
  const status = document.querySelector("#status");
  let timer;
  button.hidden = false;
  button.addEventListener("click", async () => {
    clearTimeout(timer);
    try {
      await navigator.clipboard.writeText(source.textContent.trim());
      caption.textContent = "Copied!";
      status.textContent = "Copied to clipboard.";
    } catch {
      const details = source.closest("details");
      if (details) details.open = true;
      source.hidden = false;
      source.scrollIntoView({block: "nearest"});
      const selection = window.getSelection();
      selection.selectAllChildren(source);
      caption.textContent = "Text selected";
      status.textContent = "Text selected. Use your device’s Copy command.";
    }
    timer = setTimeout(() => {
      caption.textContent = original;
      status.textContent = "";
    }, 2500);
  });
}
