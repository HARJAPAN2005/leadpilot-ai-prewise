import fs from "node:fs";
import { build } from "esbuild";
fs.mkdirSync("dist", { recursive: true });
for (const file of ["index.html", "style.css"])
  fs.copyFileSync("web/" + file, "dist/" + file);
for (const icon of "send layout-dashboard users flask-conical inbox chart-column activity plus calendar clock flame".split(
  " ",
))
  fs.copyFileSync(
    "node_modules/lucide-static/icons/" + icon + ".svg",
    "dist/" + icon + ".svg",
  );
await build({
  entryPoints: ["web/app.ts"],
  bundle: true,
  minify: true,
  outfile: "dist/app.js",
});
