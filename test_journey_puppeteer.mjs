/**
 * E2E: journey「去回答」+ noBtn must not run during journey.
 * Uses system Chrome (no Playwright browser download).
 */
import puppeteer from "puppeteer-core";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT || 8777);
const BASE = process.env.BASE || `http://127.0.0.1:${PORT}`;
const CHROME =
  process.env.CHROME ||
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

function startServer() {
  return spawn("python3", [path.join(ROOT, "serve_love_site.py"), "--port", String(PORT)], {
    cwd: ROOT,
    stdio: "ignore",
  });
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

const proc = startServer();
await sleep(1500);

let exitCode = 1;
try {
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: true,
    args: ["--no-sandbox", "--disable-setuid-sandbox"],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 900, height: 700 });
  await page.goto(`${BASE}/`, { waitUntil: "domcontentloaded", timeout: 20000 });

  for (let i = 0; i < 8; i += 1) {
    await page.click("#nextBtn");
  }

  await page.waitForSelector(".journey-mask.show", { timeout: 8000 });

  for (let step = 0; step < 5; step += 1) {
    const runaway = await page.evaluate(() => {
      const n = document.getElementById("noBtn");
      return (
        n?.classList.contains("runaway") &&
        getComputedStyle(n).visibility !== "hidden"
      );
    });
    if (runaway) {
      throw new Error(`runaway noBtn visible on journey step ${step + 1}`);
    }

    await page.evaluate(() => {
      document.getElementById("journeyBtn")?.scrollIntoView({ block: "center", inline: "nearest" });
    });
    await sleep(80);

    await page.click("#journeyBtn");
    await sleep(500);
  }

  const count = await page.$eval("#journeyCount", (el) => el.textContent.trim());
  if (count !== "6 / 6") {
    throw new Error(`expected 6/6 got ${count}`);
  }

  const label = await page.$eval("#journeyBtn", (el) => el.textContent);
  if (!label.includes("去回答")) {
    throw new Error(`expected 去回答 got ${label}`);
  }

  await page.evaluate(() => {
    document.getElementById("journeyBtn")?.scrollIntoView({ block: "center", inline: "nearest" });
  });
  await sleep(80);

  await page.click("#journeyBtn");
  await sleep(450);

  const journeyOpen = await page.$(".journey-mask.show");
  if (journeyOpen) {
    throw new Error("journey must close after 去回答");
  }

  const runawayAfter = await page.evaluate(() =>
    document.getElementById("noBtn")?.classList.contains("runaway"),
  );
  if (!runawayAfter) {
    throw new Error("noBtn should runaway after journey");
  }

  const r0 = await page.$eval("#result", (el) => el.textContent);
  const box = await page.$eval("#noBtn", (el) => {
    const r = el.getBoundingClientRect();
    return { x: r.x, y: r.y, w: r.width, h: r.height };
  });
  await page.mouse.move(box.x + box.w / 2, box.y + box.h / 2);
  await sleep(250);
  const r1 = await page.$eval("#result", (el) => el.textContent);
  if (r0 === r1) {
    throw new Error("love line should change on chase hover");
  }

  await page.click("#yesBtn");
  await browser.close();
  console.log("PASS: journey 去回答 + noBtn chase (puppeteer)");
  exitCode = 0;
} catch (err) {
  console.error("FAIL:", err.message || err);
} finally {
  proc.kill("SIGTERM");
  process.exit(exitCode);
}
