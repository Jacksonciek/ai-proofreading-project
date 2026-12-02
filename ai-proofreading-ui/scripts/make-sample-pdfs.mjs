// Regenerates public/samples/*.pdf from the document scenarios in data/demo-scenarios.json.
// Run: node scripts/make-sample-pdfs.mjs
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";

const { scenarios } = JSON.parse(readFileSync("data/demo-scenarios.json", "utf8"));
const TITLES = {
  "doc-en": "Project Nimbus - Weekly Meeting Notes (fictional sample)",
  "doc-id": "Surat Izin Tidak Masuk Kerja (contoh fiktif)",
};

const esc = (s) => s.replace(/[\\()]/g, (c) => "\\" + c);
const wrap = (text, max = 85) => {
  const lines = [];
  let line = "";
  for (const word of text.split(" ")) {
    if ((line + " " + word).trim().length > max) { lines.push(line); line = word; }
    else line = (line + " " + word).trim();
  }
  if (line) lines.push(line);
  return lines;
};

function buildPdf(title, paragraphs) {
  let y = 780;
  const ops = [`BT /F1 15 Tf 50 ${y} Td (${esc(title)}) Tj ET`];
  y -= 40;
  for (const p of paragraphs) {
    for (const l of wrap(p)) { ops.push(`BT /F1 11 Tf 50 ${y} Td (${esc(l)}) Tj ET`); y -= 16; }
    y -= 14;
  }
  const stream = ops.join("\n");
  const objs = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    `<< /Length ${stream.length} >>\nstream\n${stream}\nendstream`,
  ];
  let out = "%PDF-1.4\n";
  const offsets = [];
  objs.forEach((o, i) => { offsets.push(out.length); out += `${i + 1} 0 obj\n${o}\nendobj\n`; });
  const xref = out.length;
  out += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n`;
  offsets.forEach((o) => { out += String(o).padStart(10, "0") + " 00000 n \n"; });
  out += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
  return out;
}

mkdirSync("public/samples", { recursive: true });
// Only the fictional samples listed in TITLES are generated; other PDFs
// (e.g. the original test document) are real files and must not be overwritten.
for (const s of scenarios.filter((s) => TITLES[s.id])) {
  const pdf = buildPdf(TITLES[s.id], s.output.map((r) => r.original_text));
  writeFileSync("public/" + s.input, pdf, "latin1");
  console.log("wrote public/" + s.input);
}
