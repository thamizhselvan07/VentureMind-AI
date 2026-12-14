import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";

const root = new URL("./", import.meta.url);
const output = new URL("dist/", root);
const configuredOrigin = process.env.RAILWAY_API_ORIGIN?.trim() || "";
let apiOrigin = "";
if (configuredOrigin) {
    const url = new URL(configuredOrigin);
    if (url.protocol !== "https:" || url.origin !== configuredOrigin) {
        throw new Error("RAILWAY_API_ORIGIN must be an HTTPS origin without a trailing slash.");
    }
    apiOrigin = url.origin;
}
await mkdir(output, { recursive: true });
for (const filename of ["dashboard.css", "dashboard.js"]) {
    await copyFile(new URL(filename, root), new URL(filename, output));
}
const html = await readFile(new URL("index.html", root), "utf8");
await writeFile(new URL("index.html", output), html.replace(
    'name="venturemind-api-origin" content=""',
    `name="venturemind-api-origin" content="${apiOrigin}"`,
));
