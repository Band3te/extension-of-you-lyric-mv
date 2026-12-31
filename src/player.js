"use strict";
const $ = (id) => document.getElementById(id);
const film = $("film");
const song = new Audio();
const chapters = [
  [0, "上弦", "Winding"],
  [11.78, "苏醒", "Awakening"],
  [34.33, "学唱歌", "First lesson"],
  [50.57, "胸针", "Brooch"],
  [68.13, "心跳", "Heartbeat"],
  [96.32, "银杏", "Ginkgo"],
  [119.99, "红线", "Red thread"],
  [137.15, "早餐", "Breakfast"],
  [149, "失联", "Loss"],
  [176, "寻找", "Search"],
  [220.53, "四问", "Questions"],
  [266.13, "尾奏", "Reprise"],
  [283.48, "署名", "Credits"],
  [292, "记录", "Record"],
];
let lyrics = [],
  loadNumber = 0,
  lastChapter = -1;
const buttons = chapters.map(([time, cn, en]) => {
  const button = document.createElement("button");
  const stamp = document.createElement("time");
  const second = Math.round(time);
  stamp.textContent = [Math.floor(second / 60), second % 60]
    .map((t) => String(t).padStart(2, "0"))
    .join(":");
  button.append(stamp, cn + " · " + en);
  button.onclick = () => {
    film.currentTime = time;
    update();
  };
  $("nav").append(button);
  return button;
});
function sync() {
  if (!song.src || song.readyState < 1 || film.seeking) return;
  song.playbackRate = film.playbackRate;
  song.muted = film.muted;
  song.volume = film.volume;
  if (film.currentTime >= song.duration || film.ended) return song.pause();
  if (Math.abs(film.currentTime - song.currentTime) > 0.09)
    song.currentTime = film.currentTime;
  if (!film.paused && song.paused && film.readyState >= 3) {
    song.play().catch((error) => {
      if (error.name !== "AbortError")
        $("status").textContent =
          "请暂停后重播 · Pause and resume to enable audio.";
    });
  }
}
function update() {
  const t = film.currentTime;
  let active = 0;
  while (active + 1 < chapters.length && t >= chapters[active + 1][0]) active++;
  if (lastChapter !== active) {
    buttons[lastChapter]?.removeAttribute("aria-current");
    buttons[active].setAttribute("aria-current", "true");
    lastChapter = active;
  }
  let lo = 0,
    hi = lyrics.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (lyrics[mid].time <= t) lo = mid + 1;
    else hi = mid;
  }
  $("line").textContent = t < 291.82 && lo ? lyrics[lo - 1].text : "";
  if (film.readyState >= 3) sync();
}
for (const event of ["pause", "waiting", "seeking", "ended"])
  film.addEventListener(event, () => song.pause());
for (const event of [
  "playing",
  "seeked",
  "ratechange",
  "volumechange",
  "timeupdate",
])
  film.addEventListener(event, update);
song.onloadedmetadata = sync;
song.onerror = () => {
  if (song.src)
    $("status").textContent = "音频无法读取 · Unsupported audio file.";
};
function clearAudio() {
  song.pause();
  if (song.src) URL.revokeObjectURL(song.src);
  song.removeAttribute("src");
  song.load();
}
$("track").onchange = (e) => {
  const file = e.target.files[0];
  if (!file) return;
  film.pause();
  clearAudio();
  song.src = URL.createObjectURL(file);
  $("clear").disabled = false;
  $("status").textContent = file.name + " · 点击播放 / Press play";
};
$("words").onchange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const ticket = ++loadNumber;
  let text;
  try {
    text = await file.text();
  } catch {
    if (ticket === loadNumber)
      $("status").textContent = "读取出错 · Unable to open LRC";
    return;
  }
  if (ticket !== loadNumber) return;
  const lines = text
    .split(/\r?\n/)
    .flatMap((row) => {
      const tag = /\[(\d+):(\d+(?:\.\d+)?)\]/g;
      const content = row.replace(tag, "").trim();
      return Array.from(row.matchAll(tag), (m) => ({
        time: Number(m[1]) * 60 + Number(m[2]),
        text: content,
      }));
    })
    .sort((a, b) => a.time - b.time);
  lyrics = [];
  for (const row of lines) {
    const last = lyrics[lyrics.length - 1];
    if (last && last.time === row.time)
      last.text = [last.text, row.text].filter(Boolean).join("\n");
    else lyrics.push(row);
  }
  $("clear").disabled = false;
  $("status").textContent = file.name + " · " + lyrics.length + " cues";
  update();
};
const initial = $("status").textContent;
$("clear").onclick = () => {
  loadNumber++;
  clearAudio();
  lyrics = [];
  $("track").value = $("words").value = "";
  $("status").textContent = initial;
  $("clear").disabled = true;
  update();
};
update();
