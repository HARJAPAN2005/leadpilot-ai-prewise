import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import fs from "node:fs";
const browser = await chromium.launch({ channel: "chrome" });
const p = await browser.newPage({ viewport: { width: 1366, height: 900 } });
const errors = [];
p.on("pageerror", (e) => errors.push(e.message));
const click = (t) => p.getByRole("button", { name: t, exact: true }).click();
try {
  await p.goto(process.env.APP || "http://127.0.0.1:8126");
  await p.locator("#range").selectOption({ index: 1 });
  assert.equal(await p.locator(".bar").count(), 14);
  await p.locator(".bar").last().click();
  await p.locator("#results tr[data-id]").first().waitFor();
  await p.goBack();
  await p.locator(".stat").nth(1).click();
  assert.equal(await p.locator("#results .badge:not(.Hot)").count(), 0);
  await click("Clear");
  await p.keyboard.press("/");
  assert(
    await p.locator("#search").evaluate((x) => document.activeElement === x),
  );
  await p.fill("#search", "Nisha");
  const first = p.locator("#results tr[data-id]").first();
  await first.focus();
  await p.keyboard.press("Enter");
  const download = p.waitForEvent("download");
  await click("Save .ics");
  const file = await download;
  const text = fs.readFileSync(await file.path(), "utf8");
  assert(text.includes("DTSTART:") && !text.includes("Invalid"));
  await p.keyboard.press("Escape");
  await p.locator("#search").waitFor();
  await click("Evaluation");
  await click("offline-v1");
  await p.getByText("offline-v1 · Confusion matrix").waitFor();
  await click("Review inbox");
  const out = p.waitForEvent("download");
  await click("Export feedback");
  assert(
    JSON.parse(fs.readFileSync(await (await out).path(), "utf8")).length > 0,
  );
  await click("Playground");
  await p.locator("[name=source]").selectOption("Website");
  assert(await p.locator("[name=handle]").isDisabled());
  await p.fill("[name=email]", "repeat@example.test");
  await click("Warm");
  await click("Process enquiry");
  await p.locator("#reply").waitFor();
  const original = p.url().split("/").at(-1);
  await click("Playground");
  await p.fill("[name=email]", "repeat@example.test");
  await click("Warm");
  await click("Process enquiry");
  await p.locator("#reply").waitFor();
  assert.equal(p.url().split("/").at(-1), original);
  for (const width of [360, 390, 768, 1024, 1366]) {
    await p.setViewportSize({ width, height: 860 });
    for (let i = 0; i < 6; i++) {
      await p.locator("aside button").nth(i).click();
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        width + " page " + i,
      );
    }
  }
  assert.deepEqual(errors, []);
  console.log(
    "PASS • filters, keyboard, history, ICS, feedback, channel merge, 30 responsive checks",
  );
} finally {
  await browser.close();
}
