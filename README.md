# كشف الحضور — Kashfy

<div align="center">

**An Arabic-first academic attendance sheet generator.**  
Pick a month, exclude holidays, and export a filled `.docx` — in seconds.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-kashfy--app.web.app-blue?style=for-the-badge&logo=firebase)](https://kashfy-app.web.app)
[![Next.js](https://img.shields.io/badge/Next.js-16-black?style=for-the-badge&logo=next.js)](https://nextjs.org)
[![Firebase Hosting](https://img.shields.io/badge/Hosted%20on-Firebase-orange?style=for-the-badge&logo=firebase)](https://firebase.google.com)

</div>

---

## What is Kashfy?

Kashfy (كشفي) automates the tedious monthly task of filling in Arabic attendance sheets (كشف الحضور والانصراف).

Given a year, month, and any holidays, it:
1. Calculates all working days (Sun–Thu, skipping Fri & Sat)
2. Lets you individually check/uncheck days
3. Injects the dates directly into **your own `.docx` template** — preserving all formatting, fonts, and layout exactly as-is
4. Downloads the ready-to-print file

---

## Features

| Feature | Details |
|---|---|
| 🗓️ Smart calendar | Auto-excludes Fridays & Saturdays |
| 🚫 Holiday ranges | Add any number of holiday date ranges |
| ☑️ Day checklist | Toggle individual days before export |
| 📄 Template injection | Upload your own `.docx`; dates fill in automatically |
| 🌐 Bilingual | Full Arabic (RTL) & English (LTR) UI |
| ⚡ Client-side | Runs entirely in the browser — no server, no data sent |

---

## How to Use (Web App)

> **Live at → [https://kashfy-app.web.app](https://kashfy-app.web.app)**

1. **Upload your template** — click the 📄 upload box and select your `كشف الحضور.docx` file
2. **Select Year & Month** from the dropdowns
3. **(Optional) Add holidays** — enter date ranges to exclude
4. **Click Calculate** — the working days list appears on the right
5. **Uncheck any days** you want to exclude
6. **Click Export** — the filled `.docx` downloads instantly

### Template Format

The app expects a `.docx` with two tables:

| Table | Purpose |
|---|---|
| **Table 0** (header) | Row 0 → Col 3: month name · Col 5: year |
| **Table 1** (grid) | Rows 2–23 → Col 1: day name · Col 2: day # · Col 3: month # |

The app never modifies your original template file.

---

## Project Structure

```
kashfy/
├── academic-scheduler/          # Python CLI (original tool)
│   ├── src/
│   │   ├── calendar_engine.py   # Working-day calculation logic
│   │   └── docx_injector.py     # Template injection with python-docx
│   ├── main.py                  # CLI entry point
│   ├── create_template.py       # Template generator script
│   └── requirements.txt
│
└── academic-scheduler-web/      # Next.js web app (deployed)
    ├── app/
    │   ├── page.js              # Main UI (upload, calendar, checklist, export)
    │   └── globals.css          # Design system & all styles
    ├── lib/
    │   ├── calendarEngine.js    # Port of calendar_engine.py
    │   ├── docxExporter.js      # Template injection using PizZip + DOMParser
    │   └── i18n.js              # Arabic / English translations
    ├── firebase.json            # Firebase Hosting config
    └── package.json
```

---

## Tech Stack

### Web App
- **[Next.js 16](https://nextjs.org)** — React framework with static export
- **[PizZip](https://github.com/Stuk/pizzip)** — reads/writes `.docx` zip archives in the browser
- **Browser DOMParser** — patches `word/document.xml` XML directly (no server needed)
- **[Firebase Hosting](https://firebase.google.com/docs/hosting)** — global CDN deployment

### Python CLI
- **[python-docx](https://python-docx.readthedocs.io)** — original template injection
- **[click](https://click.palletsprojects.com)** — CLI interface

---

## Running Locally

### Web App

```bash
cd academic-scheduler-web
npm install
npm run dev
# → http://localhost:3000
```

### Python CLI

```bash
cd academic-scheduler
pip install -r requirements.txt
python main.py
```

---

## Deployment

The web app is deployed to Firebase Hosting as a fully static site.

```bash
cd academic-scheduler-web
npm run build          # builds + exports to /out
npx firebase-tools deploy --only hosting
```

---

## License

MIT — free to use, modify, and distribute.

---

<div align="center">
  Made with ☕ by <a href="https://github.com/Moha-Bremoo">Mohammed Bremoo</a>
</div>
