# AI Proofreading — Static Demo

> **Ini versi demo portfolio yang 100% statis.** Tidak ada backend, tidak ada API key, dan tidak ada request ke OpenAI atau layanan berbayar. Pengunjung cukup memilih contoh teks atau dokumen, lalu melihat hasil proofreading yang sudah disiapkan.

## Versi asli vs versi demo

| | Versi asli (`master`) | Versi demo (`static-demo`) |
|---|---|---|
| Frontend | Vue 3 + Vite + Tailwind | Sama (UI tidak diubah, hanya "mesin" di belakangnya) |
| Backend | Python Flask: `POST /api/proofread/text`, `POST /api/proofread/document` | Dihapus. Diganti mock API di `ai-proofreading-ui/src/api/proofread.js` |
| AI | LangChain + OpenAI GPT-4.1 (proofreading + OCR PDF via vision) | Hasil koreksi statis di `data/demo-scenarios.json` |
| Export | XLSX di-upload ke Cloudinary | CSV dibuat langsung di browser |
| Bahasa UI | Inggris | Inggris |
| Input | Teks bebas, upload PDF | Pilih 6 contoh teks (EN/ID) atau 3 dokumen contoh |

## Yang disimulasikan
- **Proofread teks**: chip contoh mengisi textarea (read-only). Hasil muncul setelah jeda ±400 ms (loading state tetap terlihat).
- **Proofread dokumen**: upload dinonaktifkan. Ada 3 PDF contoh di `public/samples/` dengan preview, plus tombol **Lihat sumber** yang membuka PDF di halaman terkait.
- **Download Report**: CSV (kolom sama dengan XLSX asli, tanpa kolom "Annotated").
- **Reset demo**: mengosongkan pilihan dan hasil.
- Tidak ada akun/login — aplikasi aslinya memang tidak punya auth.

## Jalankan lokal
```bash
cd ai-proofreading-ui
npm install
npm run dev      # http://localhost:5173
npm run build    # hasil statis di ai-proofreading-ui/dist
```

## Deploy
Live: https://ai-proofreading-jacksonciek.vercel.app (project Vercel `ai-proofreading-jacksonciek`)

**Vercel (dipakai sekarang)**: `vercel.json` sudah mengatur install, build, dan output `ai-proofreading-ui/dist`. Tidak perlu env var.
- Lewat CLI (cara deploy saat ini): `cd ai-proofreading-ui && npm run build`, lalu dari folder `dist` jalankan `npx vercel deploy --prod` dan pilih project `ai-proofreading-jacksonciek`.
- Lewat Git: Vercel → Add New → Project → import repo ini, Production Branch `master`.

**Netlify (cadangan)**: `netlify.toml` juga tersedia. Situs `ai-proofreading-jacksonciek` sudah dibuat di Netlify, tapi belum bisa deploy karena kredit akun habis.

## Panduan dan flow demo
- Setiap kali halaman dibuka, muncul guided tour 10 langkah yang menjalankan alur utama secara otomatis (bisa Back/Skip, tombol panah, Esc).
- Badge "Demo mode" ada di kiri bawah.
- Flow lengkap untuk presentasi dan deskripsi portfolio: [FLOW_AI_Proofreading.md](FLOW_AI_Proofreading.md).

## Branch
- `before-demo`: kode asli sebelum diubah jadi demo (Flask + OpenAI).
- `master` / `static-demo`: versi demo statis terbaru.

## Mengedit data demo
Semua skenario ada di `ai-proofreading-ui/data/demo-scenarios.json`. Setiap skenario punya:
- `id`, `mode` (`text` / `document`), `language` (`english` / `indonesian`), `label` (teks tombol)
- `input`: teks contoh, atau path PDF untuk mode dokumen
- `output`: array paragraf berformat sama dengan respons backend asli (`original_text`, `edited_text`, `condensed_summary`, `annotation_list`)
- `source`: `label`, dan untuk dokumen juga `pdf` + `page`

Kalau teks skenario dokumen diubah, buat ulang PDF-nya:
```bash
cd ai-proofreading-ui
node scripts/make-sample-pdfs.mjs
```

Sumber data: contoh bahasa Inggris dari test asli (`tests/grammar_linter_test.py` di branch `master`). Contoh teks "Stok barang habis" dan PDF `Contoh_Paragraf_Full_Page_Grammar_Berantakan.pdf` berasal dari data uji asli (Postman). Contoh bahasa Indonesia lainnya, `meeting-notes-en.pdf`, dan `surat-izin-id.pdf` adalah **contoh fiktif** buatan untuk demo ini. Skenario dokumen boleh punya `page` per paragraf di `output` supaya "Lihat sumber" membuka halaman yang tepat. Script PDF hanya membuat ulang PDF fiktif, tidak menyentuh PDF asli.
