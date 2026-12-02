# AI Proofreading — Demo Flow

**Live demo:** https://ai-proofreading-jacksonciek.netlify.app

## What it is
AI Proofreading is a web app that checks writing for grammar, sentence structure, punctuation and capitalization in **English** and **Indonesian**. Instead of silently rewriting the text, it shows the original next to the corrected version, summarizes each paragraph, and explains every single correction, so the writer learns why something was wrong.

It works on two kinds of input:
- **Text**: a pasted paragraph.
- **Documents**: a whole PDF, proofread paragraph by paragraph.

## How the original product works
- A **Vue 3 + Tailwind** web interface talks to a **Python Flask** API.
- The API sends each paragraph to **OpenAI GPT-4.1** (via LangChain) with a language-specific proofreading prompt. The model returns the text with inline correction tags (replace / insert / remove + a comment), which the server parses into structured corrections.
- For PDFs, each page is rendered to an image and read with GPT-4.1 vision (OCR), then split into paragraph chunks and proofread in parallel.
- Results can be exported as a spreadsheet report (XLSX uploaded to Cloudinary).

## About this demo
The public demo is a static version: it runs entirely in the browser, with no backend, no API key and no AI calls. Every sample has a prepared result in the exact format the real API returns, so visitors see the real interface and the real flow instantly, without signing up or uploading anything. A guided tour opens on every page load, and a "Demo mode" badge sits in the bottom-left corner.

## Guided tour (shown on every visit)
1. **Welcome**: what the app does.
2. **Two ways to proofread**: highlights the *Text Input* / *Document Upload* switch.
3. **Pick the language**: switches the language to English.
4. **Choose a sample text**: selects "Rainy day sale", a paragraph with tense, capitalization and punctuation mistakes.
5. **Run the proofreader**: highlights the *Proofread Text* button.
6. **Original vs. corrected**: runs the proofreader and shows both versions side by side, plus a summary.
7. **See every correction**: opens *Show Details* (each change with original words, fix and reason). Also points out *Copy Result* and *Download Report (CSV)*.
8. **Proofread a whole document**: switches to Document Upload in Indonesian and previews a real two-page test PDF written in very informal language.
9. **Results per paragraph**: proofreads the PDF. Each paragraph gets its own card, rewritten into standard Indonesian, and *View source* opens the PDF on the page it came from.
10. **Your turn**: points to *Reset demo* and invites the visitor to explore.

The visitor can go Back, Skip, or use the arrow keys / Esc.

## Demo flow to present (about 2 minutes)
1. Open the site and let the tour run. Or skip it and do the steps below by hand.
2. **Text, English**: choose *Text Input* and *English*, pick **Rainy day sale**, then click **Proofread Text**. Point out "dont" → "didn't" and "go" → "went" in the side-by-side view, then open **Show Details** to show the explanation for each fix.
3. **Text, Indonesian**: switch to *Indonesian* and pick **Out of stock**. This is a long run-on sentence in casual Indonesian. Show how it is split into clear sentences in standard Indonesian.
4. **Document**: switch to *Document Upload*, pick **Contoh_Paragraf_Full_Page_Grammar_Berantakan.pdf**, preview it, then click **Proofread Document**. Scroll through the four paragraph cards and click **View source** on a page-2 paragraph to jump to that page in the PDF.
5. **Export**: click **Download Report (CSV)** to get every paragraph and correction in a spreadsheet.
6. **Reset demo** to start over.

## Samples available
| Mode | Language | Sample | Origin |
|---|---|---|---|
| Text | English | Rainy day sale | Original project test suite |
| Text | English | Pizza lover | Original project test suite |
| Text | English | Closed shop | Original project test suite |
| Text | Indonesian | Office meeting | Fictional, written for the demo |
| Text | Indonesian | Bu Sari bakery | Fictional, written for the demo |
| Text | Indonesian | Out of stock | Original API test request |
| Document | English | meeting-notes-en.pdf | Fictional, written for the demo |
| Document | Indonesian | surat-izin-id.pdf | Fictional, written for the demo |
| Document | Indonesian | Contoh_Paragraf_Full_Page_Grammar_Berantakan.pdf (2 pages) | Original project test document |

## Key features to highlight
- Explains every correction (original → corrected + reason) instead of a silent rewrite.
- Bilingual: English and Indonesian, each with its own proofreading rules.
- Whole-document proofreading from PDFs, including scanned pages (OCR in the original version).
- One-line summary per paragraph.
- Exportable report.
- Clean, animated glassmorphism UI.

## Demo vs. original
| | Original | Demo |
|---|---|---|
| Proofreading | Live GPT-4.1 on any text | Prepared results for 9 samples |
| Input | Free typing and PDF upload | Pick a sample text or sample PDF |
| Report | XLSX uploaded to Cloudinary | CSV generated in the browser |
| Backend | Flask API | None (static site) |

**Tech:** Vue 3, Vite, Tailwind CSS · Python, Flask, LangChain, OpenAI GPT-4.1 (text + vision), PyMuPDF, openpyxl, Cloudinary.

© 2026 Jackson Lawrence. All rights reserved. Licensed for viewing only. No use without written permission.
