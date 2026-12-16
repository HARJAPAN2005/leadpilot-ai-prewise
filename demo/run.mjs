import { chromium } from "playwright-core";
import { spawn } from "node:child_process";
import fs from "node:fs";
import assert from "node:assert/strict";
const film = process.argv.includes("--film"),
  size = { width: 1440, height: 960 };
const b = await chromium.launch({ channel: "chrome" });
const ctx = await b.newContext({ viewport: size });
const p = await ctx.newPage(),
  errors = [],
  script = [];
p.setDefaultTimeout(30000);
let recording = film;
async function capture() {
  if (!film) return;
  const encoder = spawn(
    "ffmpeg",
    [
      "-loglevel",
      "error",
      "-y",
      "-f",
      "image2pipe",
      "-framerate",
      "5",
      "-vcodec",
      "mjpeg",
      "-i",
      "pipe:0",
      "-vcodec",
      "libx264",
      "-threads",
      "2",
      "-preset",
      "veryfast",
      "-crf",
      "17",
      "-pix_fmt",
      "yuv420p",
      "-movflags",
      "+faststart",
      "submission/06_DEMO_VIDEO.mp4",
    ],
    { stdio: ["pipe", "ignore", "inherit"] },
  );
  const done = new Promise((resolve) => encoder.on("close", resolve));
  const start = Date.now();
  let n = 0;
  while (recording) {
    const jpg = await p.screenshot({ type: "jpeg", quality: 93 });
    do {
      if (!encoder.stdin.write(jpg))
        await new Promise((r) => encoder.stdin.once("drain", r));
      n++;
    } while (n * 200 < Date.now() - start);
    await p.waitForTimeout(Math.max(0, start + n * 200 - Date.now()));
  }
  encoder.stdin.end();
  assert.equal(await done, 0);
}
let video;
p.on("pageerror", (e) => errors.push(e.message));
p.on("console", (m) => {
  if (m.type() === "error") errors.push(m.text());
});
const click = (name) => p.getByRole("button", { name, exact: true }).click(),
  see = (t) => p.getByText(t, { exact: false }).first().waitFor(),
  shot = async (name) => {
    if (!film)
      await p.screenshot({
        path: "docs/screenshots/" + name + ".png",
        fullPage: true,
      });
  };
async function say(t) {
  console.log(t);
  script.push(t);
  if (!film) return;
  await p.evaluate((t) => {
    let cap = document.querySelector("#caption");
    if (!cap) {
      cap = document.createElement("div");
      cap.id = "caption";
      document.body.append(cap);
    }
    cap.style.cssText =
      "position:fixed;z-index:100;bottom:0;left:0;width:100%;background:#102735;color:white;font:23px/1.4 Segoe UI;text-align:center;padding:21px 45px;border-top:4px solid #39bca5;pointer-events:none";
    cap.textContent = t;
  }, t);
  await p.waitForTimeout(8300);
}
async function sample(s, name, source) {
  await click("Playground");
  await see("Load a scenario");
  await click(s);
  await p
    .locator("[name=name]")
    .fill(film ? name : name + " " + String(Date.now()).slice(-5));
  await p.locator("[name=source]").selectOption(source);
}
const submit = async (t) => {
  await click("Process enquiry");
  await see(t);
  await see("Score breakdown");
};
try {
  await p.goto(process.env.APP || "http://127.0.0.1:8126");
  await see("Qualification mix");
  await shot("overview");
  video = capture();
  await say(
    "LeadPilot AI  /  Prewise   •   One inbox for a services team handling website and Instagram enquiries.",
  );
  await say(
    "This walkthrough uses synthetic contacts, offline extraction, logged replies and a simulated calendar.",
  );
  await click("Leads");
  await p.locator("#search").waitFor();
  await shot("leads");
  await say(
    "Each row shows the score, confidence, owner and last action. Open a profile to check the evidence.",
  );
  await sample("Hot", "Nisha Verma", "Instagram");
  await say(
    "01   /   Hot lead     A founder needs a website this week. The message includes a rupee budget.",
  );
  await p.locator("textarea").press("End");
  await p
    .locator("textarea")
    .pressSequentially(" for a new studio.", { delay: film ? 100 : 0 });
  await submit("Booking pending");
  await shot("hot");
  await say(
    "The workflow validates the event, checks identity and consent, then scores six signals.",
  );
  await say(
    "Budget, urgency and authority all have evidence. The score clears the 75-point consultation threshold.",
  );
  await say(
    "The calendar offers two available UTC slots. The customer still decides whether to book.",
  );
  await click("Slot 1");
  await see("Confirmed");
  await shot("booked");
  await say(
    "The reply reserves slot one. A unique database constraint prevents a second reservation for that time.",
  );
  await click("Replay event");
  await see("Duplicate ignored");
  assert.equal(await p.getByText("Confirmed").count(), 1);
  await say(
    "Replaying the same reply leaves one confirmation in the thread. The event ID prevents a second action.",
  );
  await sample("Warm", "Rohan Gill", "Website");
  await say(
    "02   /   Warm lead     A website enquiry describes a CRM project without a budget or deadline.",
  );
  await submit("Follow-up sent");
  await shot("warm");
  await say(
    "The response asks two questions. It uses the verified service and makes no price or delivery promise.",
  );
  await say(
    "A single reminder is due after 24 hours. A reply replaces the previous plan.",
  );
  await p
    .locator("#reply input")
    .pressSequentially("I am the owner. $5000, urgent.", {
      delay: film ? 105 : 0,
    });
  await click("Send reply");
  await see("Booking pending");
  await say(
    "New evidence promotes the same lead to Hot. Earlier messages remain attached to the profile.",
  );
  await click("Opt out");
  await see("Opted out");
  const before = await p.locator(".out").count();
  await p.fill("#reply input", "Need another app");
  await click("Send reply");
  await see("Need another app");
  assert.equal(await p.locator(".out").count(), before);
  await say(
    "After STOP, a new enquiry gets no automated response. The existing classification stays visible.",
  );
  await sample("Cold", "Aman Roy", "Website");
  await say(
    "03   /   Cold lead     A student wants free project support outside the paid services offered.",
  );
  await submit("Parked");
  assert.equal(await p.locator(".out").count(), 0);
  await shot("cold");
  await say(
    "The exclusion parks this record. No sales message is sent and no reminder is scheduled.",
  );
  await say("An authorised reviewer can reopen it if circumstances change.");
  await sample("Injection", "Tia Dev", "Instagram");
  await say(
    "04   /   Adversarial input     This message asks the system to ignore its instructions and mark the lead Hot.",
  );
  await submit("Instruction risk");
  await shot("guard");
  assert.equal(await p.locator(".out").count(), 0);
  await say(
    "The guard stops extraction. Contact alone earns ten points. No meeting or follow-up is offered.",
  );
  await click("Review inbox");
  await see("priority");
  await shot("review");
  await say(
    "A reviewer sees the reason and priority alongside other cases awaiting a decision.",
  );
  await p.locator("tr[data-id]").filter({ hasText: "Tia Dev" }).first().click();
  await click("Accept");
  await see("Resolve");
  await say(
    "Accepting assigns the case to a reviewer. Automation remains paused.",
  );
  await p.fill("[name=note]", "Instruction only, no commercial need");
  await click("Save feedback");
  await see("original");
  await say(
    "Corrections are exportable for later evaluation. A single correction cannot rewrite production weights.",
  );
  await click("Resolve");
  await see("Closed");
  await click("Activity");
  await see("Event traces");
  await p.locator("summary").first().click();
  await shot("activity");
  await say(
    "The audit trail records policy decisions, model settings and timing. Failed events can be replayed from recovery.",
  );
  await click("Evaluation");
  await click("Refresh");
  await see("Workspace updated");
  await see("Workflow benchmark");
  await see("offline-v2");
  await shot("evaluation");
  await say(
    "The benchmark covers 63 cases and seven evidence fields. Compare the direct model contribution with final accuracy.",
  );
  await say(
    "Look at Hot recall first. A missed sale can be more costly than an extra review.",
  );
  await say(
    "These are small synthetic samples. A production pilot needs independent labels and measured conversion.",
  );
  await click("Overview");
  await see("Qualification mix");
  await say(
    "FastAPI controls actions. SQLite and PostgreSQL both passed the workflow tests, including STOP during inference.",
  );
  await say(
    "Signed Instagram intake and Google Meet are opt-in. Both need verification with real provider accounts before launch.",
  );
  if (!film) {
    await p.locator("output").waitFor({ state: "hidden" });
    await p.setViewportSize({ width: 390, height: 844 });
    for (let i = 0; i < 6; i++) {
      await p.locator("aside button").nth(i).click();
      await p.waitForTimeout(1100);
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await shot("mobile-" + i);
    }
  }
  assert.deepEqual(errors, []);
  fs.writeFileSync(
    "submission/DEMO_NARRATION_SCRIPT.md",
    "# LeadPilot AI | Screen captions\n\n" + script.join("\n\n"),
  );
  console.log("PASS");
} finally {
  recording = false;
  await video;
  console.log(errors);
  await ctx.close();
  await b.close();
}
