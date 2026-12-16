import fs from "node:fs";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright-core";
const b = await chromium.launch({ channel: "chrome" });
const p = await b.newPage();
for (const f of fs.readdirSync(".tmp").filter((f) => /^\d\d_.*html$/.test(f))) {
  await p.goto(pathToFileURL(".tmp/" + f).href);
  await p.pdf({
    path: "submission/" + f.replace(".html", ".pdf"),
    printBackground: true,
    preferCSSPageSize: true,
  });
}
await p.goto(pathToFileURL("docs/WORKFLOW.svg").href);
await p.locator("svg").screenshot({ path: "docs/WORKFLOW.png" });
await b.close();
