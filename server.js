#!/usr/bin/env node
// server.js — PIXELPIT, стрийминг на ASCII анимациите през HTTP (стил parrot.live).
//
//   curl localhost:3000            -> папагал (по подразбиране)
//   curl localhost:3000/matrix     -> Matrix дъжд
//   curl localhost:3000/fire       -> Doom огън
//   ... и т.н.
//
// Сървърът пуска реалния toy като подпроцес и стриймва stdout-а му към curl.
// Нужни на хоста: node, python3, bash.  Няма външни npm зависимости.

"use strict";

const http = require("http");
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

const ROOT = __dirname;
const PORT = parseInt(process.env.PORT || "3000", 10);

// bootstrap-скриптът за "цялото PIXELPIT с една команда" (curl .../menu | bash)
const INSTALL_SH = (() => {
  try { return fs.readFileSync(path.join(ROOT, "install.sh"), "utf8"); }
  catch { return "#!/usr/bin/env bash\necho 'install.sh липсва' >&2\nexit 1\n"; }
})();
const INSTALL_ROUTES = new Set(["install", "menu", "all", "pixelpit", "sh"]);

// маршрут -> как се пуска toy-а (път спрямо repo-то)
const TOYS = {
  parrot:    { cmd: "bash",    args: ["parrot/parrot.sh"],      desc: "Party parrot" },
  matrix:    { cmd: "python3", args: ["-u", "matrix/matrix.py"], desc: "Matrix дъжд" },
  fire:      { cmd: "python3", args: ["-u", "fire/fire.py"],      desc: "Doom огън" },
  fireworks: { cmd: "python3", args: ["-u", "fireworks/fireworks.py"], desc: "Фойерверки" },
  warp:      { cmd: "python3", args: ["-u", "warp/warp.py"],      desc: "Космически warp" },
  donut:     { cmd: "python3", args: ["-u", "donut/donut.py"],    desc: "3D поничка" },
  ocean:     { cmd: "python3", args: ["-u", "aquarium/ocean.py"], desc: "Океан с акула" },
  aquarium:  { cmd: "python3", args: ["-u", "aquarium/aquarium.py"], desc: "Аквариум" },
  dodo:      { cmd: "bash",    args: ["dodo/dodo.sh"],            desc: "Party dodo" },
  seasons:   { cmd: "python3", args: ["-u", "dodo/seasons.py"],   desc: "Сезони" },
};

const DEFAULT_TOY = "parrot";

function isBrowser(ua) {
  if (!ua) return false;              // няма User-Agent -> третирай като curl
  ua = ua.toLowerCase();
  if (ua.includes("curl") || ua.includes("wget") || ua.includes("httpie")) return false;
  return ua.includes("mozilla");      // истинските браузъри се представят като Mozilla
}

function clamp(v, lo, hi, dflt) {
  const n = parseInt(v, 10);
  if (Number.isNaN(n)) return dflt;
  return Math.max(lo, Math.min(hi, n));
}

function helpPage(host) {
  const base = `curl ${host}`;
  const rows = Object.entries(TOYS)
    .map(([name, t]) => `  ${base}/${name.padEnd(10)} # ${t.desc}`)
    .join("\n");
  return `PIXELPIT — ASCII играчки за терминала 🎆

ЦЯЛОТО меню с всички toys (вкл. Pac-Man) с една команда:

  curl -sL ${host}/menu | bash

Или стриймни конкретна анимация:

  ${base}

${rows}

Размер (по избор):  ${base}/fire?w=120&h=40

Код: https://github.com/gpsn0w/pixelpit
`;
}

const server = http.createServer((req, res) => {
  let urlPath;
  let query;
  try {
    const u = new URL(req.url, "http://localhost");
    urlPath = u.pathname.replace(/^\/+|\/+$/g, "").toLowerCase();
    query = u.searchParams;
  } catch {
    res.writeHead(400).end("bad request\n");
    return;
  }

  if (urlPath === "favicon.ico" || urlPath === "robots.txt") {
    res.writeHead(404).end();
    return;
  }

  // цялото PIXELPIT с една команда:  curl -sL <host>/menu | bash
  if (INSTALL_ROUTES.has(urlPath)) {
    res.writeHead(200, {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "no-cache",
    });
    res.end(INSTALL_SH);
    return;
  }

  const toyName = urlPath === "" ? DEFAULT_TOY : urlPath;
  const toy = TOYS[toyName];
  const host = req.headers.host || `localhost:${PORT}`;

  // Браузър (или непознат маршрут) -> покажи помощ, не стриймвай
  if (!toy || isBrowser(req.headers["user-agent"])) {
    res.writeHead(toy ? 200 : 404, {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "no-cache",
    });
    res.end(helpPage(host));
    return;
  }

  const cols = clamp(query.get("w"), 20, 300, 110);
  const rows = clamp(query.get("h"), 10, 120, 30);

  res.writeHead(200, {
    "Content-Type": "text/plain; charset=utf-8",
    "Cache-Control": "no-cache",
    "Transfer-Encoding": "chunked",
  });

  const child = spawn(toy.cmd, toy.args, {
    cwd: ROOT,
    detached: true, // собствена process-група, за да убиваме и внуците (python под bash)
    env: {
      ...process.env,
      TERM: "xterm-256color",
      COLUMNS: String(cols),
      LINES: String(rows),
      PYTHONUNBUFFERED: "1",
    },
    stdio: ["ignore", "pipe", "ignore"],
  });

  let dead = false;
  const kill = () => {
    if (dead) return;
    dead = true;
    try { process.kill(-child.pid, "SIGTERM"); } catch {}
    setTimeout(() => { try { process.kill(-child.pid, "SIGKILL"); } catch {} }, 400);
  };

  child.stdout.pipe(res);
  child.on("error", () => { try { res.end(); } catch {} });
  child.on("exit", () => { try { res.end(); } catch {} });

  // клиентът затвори (Ctrl+C на curl) -> спри toy-а
  req.on("close", kill);
  res.on("close", kill);
});

server.listen(PORT, () => {
  console.log(`PIXELPIT на http://localhost:${PORT}  (curl localhost:${PORT})`);
});
