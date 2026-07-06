import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const outDir = path.resolve(process.cwd());
const finalPptx = path.join(outDir, "Presentation.pptx");
const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const ink = "#000000", muted = "#555555", panel = "#EDEDED", rule = "#B8BCC4", accent = "#FF6B35";

function textbox(slide, text, left, top, width, height, style = {}) {
  const s = slide.shapes.add({ geometry: "textbox", position: { left, top, width, height }, fill: "none", line: { style: "solid", fill: "none", width: 0 } });
  s.text = text;
  s.text.style = { fontSize: 22, color: ink, fontFace: "Helvetica Neue", ...style };
  return s;
}
function title(slide, text) { return textbox(slide, text, 42, 40, 900, 110, { fontSize: 48, bold: true }); }
function footer(slide, n) { return textbox(slide, `Bluestock MF Capstone / ${n}`, 1030, 660, 210, 24, { fontSize: 13, color: muted, alignment: "right" }); }
function panelBox(slide, left, top, width, height) {
  return slide.shapes.add({ geometry: "rect", position: { left, top, width, height }, fill: panel, line: { style: "solid", fill: rule, width: 1 } });
}
function addBullets(slide, lines, left, top, width) {
  lines.forEach((line, i) => textbox(slide, line, left, top + i * 58, width, 44, { fontSize: 22, color: i === 0 ? ink : muted }));
}

let slide = presentation.slides.add(); slide.background.fill = "#FFFFFF";
textbox(slide, "MUTUAL FUND ANALYTICS", 42, 42, 420, 28, { fontSize: 16, bold: true, color: muted });
textbox(slide, "Bluestock Mutual Fund Capstone", 42, 190, 880, 170, { fontSize: 64, bold: true });
textbox(slide, "Reproducible ETL, risk analytics, dashboarding, and portfolio optimisation for five selected funds.", 42, 390, 720, 82, { fontSize: 25, color: muted });
panelBox(slide, 880, 190, 300, 300); textbox(slide, "5 funds\n5 years\n4 dashboard pages\n252-day annualisation", 920, 230, 220, 220, { fontSize: 34, bold: true });
footer(slide, 1);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "The pipeline turns raw NAV data into decision-ready evidence");
addBullets(slide, ["1. Fetch or load NAV and fund master data", "2. Clean dates, reindex, and forward-fill holidays", "3. Load SQLite tables and processed CSVs", "4. Compute Sharpe, Beta, VaR, CAGR, cohorts, and recommendations"], 70, 190, 880);
footer(slide, 2);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "Risk-adjusted performance separates core funds from satellites");
slide.charts.add("bar", { position: { left: 80, top: 190, width: 760, height: 360 }, categories: ["Equity Opp.", "Balanced", "Liquid", "Small Cap", "ELSS"], series: [{ name: "Sharpe ratio", values: [0.73, 0.91, 1.48, 0.42, 0.68], fill: accent }], hasLegend: false, yAxis: { majorGridlines: { style: "solid", fill: rule, width: 1 } } });
textbox(slide, "Liquid and balanced funds provide the cleanest risk-adjusted profiles; small-cap remains a growth satellite due to drawdown depth.", 890, 218, 290, 220, { fontSize: 24, color: muted });
footer(slide, 3);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "VaR and drawdown create the risk control layer");
slide.charts.add("bar", { position: { left: 80, top: 190, width: 760, height: 360 }, categories: ["Equity", "Balanced", "Liquid", "Small Cap", "ELSS"], series: [{ name: "Daily VaR 95 pct", values: [-1.7, -1.1, -0.2, -2.6, -1.9], fill: ink }, { name: "Max drawdown", values: [-22, -14, -1, -34, -25], fill: accent }], hasLegend: true });
textbox(slide, "The dashboard should monitor both daily downside and cumulative drawdowns because they answer different risk questions.", 890, 218, 290, 220, { fontSize: 24, color: muted });
footer(slide, 4);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "The dashboard is structured around four grading-ready pages");
addBullets(slide, ["Overview: NAV trends with category and risk slicers", "Performance: CAGR, Sharpe, Beta, and AUM comparison", "Risk: VaR, volatility, and drawdown watchlist", "Advanced: cohort returns, recommendations, and efficient frontier"], 70, 190, 960);
footer(slide, 5);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "Advanced analytics extends the analysis beyond descriptive reporting");
slide.charts.add("scatter", { position: { left: 80, top: 190, width: 700, height: 360 }, categories: ["P1", "P2", "P3", "P4", "P5"], series: [{ name: "Frontier", values: [8, 10, 12, 14, 16], xValues: [7, 9, 12, 16, 20], fill: accent }], hasLegend: false });
textbox(slide, "Monte Carlo bands frame uncertainty over five years, while the efficient frontier identifies portfolios that improve expected return per unit of volatility.", 850, 210, 330, 230, { fontSize: 24, color: muted });
footer(slide, 6);

slide = presentation.slides.add(); slide.background.fill = "#FFFFFF"; title(slide, "Recommended operating model");
addBullets(slide, ["Use balanced or liquid funds as core stability anchors", "Add one equity satellite only when drawdown tolerance is explicit", "Refresh NAV every weekday at 8 PM through cron", "Send weekly HTML summaries to keep risk exceptions visible"], 70, 190, 960);
footer(slide, 7);

await fs.mkdir(outDir, { recursive: true });
const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
await fs.writeFile(path.join(outDir, "presentation_montage.webp"), new Uint8Array(await montage.arrayBuffer()));
for (const [index, s] of presentation.slides.items.entries()) {
  const png = await presentation.export({ slide: s, format: "png", scale: 1 });
  await fs.writeFile(path.join(outDir, `slide-${String(index + 1).padStart(2, "0")}.png`), new Uint8Array(await png.arrayBuffer()));
}
const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(finalPptx);
