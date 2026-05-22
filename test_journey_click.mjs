import { chromium } from "playwright";

const BASE = process.env.BASE || "http://127.0.0.1:8777";

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 900, height: 700 } });
await page.goto(`${BASE}/`, { waitUntil: "domcontentloaded" });

for (let i = 0; i < 8; i += 1) {
  await page.click("#nextBtn");
}

if (!(await page.locator(".journey-mask.show").isVisible())) {
  throw new Error("journey should open");
}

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
  await page.click("#journeyBtn");
  await page.waitForTimeout(120);
}

const count = await page.locator("#journeyCount").innerText();
if (count !== "6 / 6") {
  throw new Error(`expected 6/6 got ${count}`);
}

await page.click("#journeyBtn");
await page.waitForTimeout(400);

if (await page.locator(".journey-mask.show").count()) {
  throw new Error("journey must close after 去回答");
}

const runawayAfter = await page.evaluate(() =>
  document.getElementById("noBtn")?.classList.contains("runaway"),
);
if (!runawayAfter) {
  throw new Error("noBtn should runaway after journey");
}

const r0 = await page.locator("#result").innerText();
const box = await page.locator("#noBtn").boundingBox();
await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
await page.waitForTimeout(200);
const r1 = await page.locator("#result").innerText();
if (r0 === r1) {
  throw new Error("love line should change on chase");
}

await page.click("#yesBtn");
await browser.close();
console.log("PASS: journey 去回答 + chase");
