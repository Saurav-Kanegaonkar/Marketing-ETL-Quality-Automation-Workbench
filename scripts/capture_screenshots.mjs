import { chromium } from "playwright";

const baseUrl = process.env.ARTIFACT_URL || "http://127.0.0.1:4173";

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
await page.goto(baseUrl, { waitUntil: "networkidle" });

await page.locator("#command-center").screenshot({ path: "docs/images/command-center.png" });

await page.getByRole("button", { name: "QC Matrix" }).click();
await page.locator("#qc-matrix").screenshot({ path: "docs/images/qc-matrix.png" });

await page.getByRole("button", { name: "Report Handoff" }).click();
await page.locator("#report-handoff").screenshot({ path: "docs/images/report-handoff.png" });

await page.getByRole("button", { name: "Docs and Automation" }).click();
await page.locator("#documentation-automation").screenshot({ path: "docs/images/documentation-automation.png" });

await browser.close();
console.log("Captured portfolio artifact screenshots.");
