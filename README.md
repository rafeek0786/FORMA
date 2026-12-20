<p align="center"><img src="public/mark.svg" width="64" alt="FORMA logo"></p>

<h1 align="center">FORMA — Resume Analyzer and Builder</h1>
<p align="center"><strong>Shape Your Future.</strong></p>
<p align="center">Read the text a parser sees. Compare it with a job posting. Build a searchable PDF.</p>
<p align="center"><a href="#quick-start-for-windows">Quick start</a> · <a href="#workspace-tour">Workspace tour</a> · <a href="#how-scoring-works">Scoring</a> · <a href="docs/VERIFICATION.md">Test results</a> · <a href="SECURITY.md">Privacy</a></p>

![FORMA overview showing a readiness trend, four saved analyses and recent work for a synthetic account](docs/screenshots/overview.png)

FORMA is a local Windows application for revising a resume against the work you have actually done. It explains where a score came from, highlights gaps and lets you check the final PDF by reading it back into the analyzer. The installed app runs offline without a cloud account, paid API or resident language model.

## Quick start for Windows

**Existing installation on the development laptop** · Open the FORMA folder in VS Code, choose **Terminal → New Terminal** and run this machine-specific command in PowerShell.

```powershell
& "$env:USERPROFILE\Documents\Codex\FORMA-build\venv\Scripts\python.exe" -B .\start.py
```

Wait for **Application running successfully**. Windows opens the default browser. If needed, open [http://127.0.0.1:8610](http://127.0.0.1:8610) yourself. Sign in with your local account or select **Create account** on first use. Keep the terminal open. Press **Ctrl+C** there to stop FORMA.

Add `--no-browser` to the command to launch without a browser window. If the port is occupied, check for an existing FORMA terminal before trying again.

<details>
<summary><strong>First installation on another Windows machine</strong></summary>

Use 64-bit Python 3.11, Node.js 24 with npm, and the standard Windows Arial, Arial Bold and Georgia Bold fonts. Installation needs network access. Open PowerShell at the project root. Use an unused environment path outside any synced folder.

```powershell
$venv = "$env:LOCALAPPDATA\FORMA-tools\.venv"
py -3.11 -m venv $venv
& "$venv\Scripts\python.exe" -m pip install --require-hashes -r requirements.txt
& "$venv\Scripts\python.exe" -m pip check
npm.cmd ci
npm.cmd run build
& "$venv\Scripts\python.exe" -B .\start.py
```

Stop if any step fails. Use the last command on subsequent launches in the same terminal, or set `$venv` again in a new one. The Python launcher serves the built UI and API together. No separate Node.js development server is needed.

</details>

## Workspace tour

| Area | What to do |
| --- | --- |
| **Overview** | Review counts, open recent work and select a point on the readiness chart to inspect its date and score. |
| **Analyzer** | Upload a text PDF or DOCX. Read the extracted text before relying on section detection, recognized skills and suggestions. |
| **Job Matcher** | Pick a saved analysis, paste a job description and compare required, mentioned and preferred skills. Open the evidence behind each match. |
| **Builder** | Enter your contact details, summary, experience, education, skills, projects, certifications and achievements. Wait for **Saved locally** before leaving. Duplicate a draft to tailor a separate version. |
| **Templates** | Choose Minimal, Professional, Modern, Executive, Fresher or ATS single column. Switch the template in the builder without rewriting the content. |
| **History** | Reopen saved analyses, drafts and job matches. Deleting an analysis also removes its linked comparisons. |
| **Settings** | Change the display name, review storage information or confirm account deletion. Use the header control for light or dark mode. |

**Try a complete revision.** Analyze a resume and compare it with a job posting. Choose a template and write the relevant evidence in your own words. Add only qualifications you can support. Select **Download PDF**, then analyze that PDF to check the extracted text and reading order. Builder drafts and uploaded analyses are separate records.

### Screenshots

All captures use fictional test data in the running application.

<details>
<summary>Resume analysis and job evidence</summary>

![Resume analysis with readiness evidence](docs/screenshots/analysis.png)

![Weighted skills with job description evidence and missing terms](docs/screenshots/match.png)

</details>

<details>
<summary>Template studio and live resume preview</summary>

![All six templates in the studio](docs/screenshots/studio.png)

![Modern template with editable sections and a live preview](docs/screenshots/builder.png)

</details>

<details>
<summary>Local sign-in and mobile dark mode</summary>

![FORMA sign-in page](docs/screenshots/login.png)

<img src="docs/screenshots/mobile.png" width="310" alt="Narrow dark-mode overview">

</details>

## How scoring works

**Readiness v1** uses explicit rules on extracted text. The six maximum contributions are contact details (20), section structure (20), action statements (20), measurable detail (16), readable extraction (14) and length guidance (10). The trend uses up to ten analyses on the same rubric. Different resumes can appear together.

**Skill coverage v2** recognizes English phrases and selected aliases. Each unique skill takes its strongest priority in the job text. Required skills carry three points, other mentions two and preferred skills one. The percentage is the rounded share of recognized points found in the resume. In the example above, Python, SQL and Excel account for seven of eleven points, giving 64%. A posting without recognized terms has no score. Earlier comparisons keep their original versions.

Both measures are editing aids. They cannot determine actual proficiency, predict hiring outcomes or reproduce a particular employer's screening system. A phrase can occur in an unrelated context. Confirm each suggestion against the original document.

## Architecture

```text
Browser · React + TypeScript · Vite production assets
    │  same origin at 127.0.0.1
    ▼
FastAPI + Uvicorn ── local accounts, sessions and owner checks
    ├── PDF / DOCX worker → extracted text → readiness and skill rules
    ├── Draft layout → SVG preview and searchable ReportLab PDF
    └── SQLite → accounts, sessions and versioned records
```

| Source | Responsibility |
| --- | --- |
| [start.py](start.py) · [server.py](server.py) · [storage.py](storage.py) | Startup, HTTP API, schema initialization and per-account persistence |
| [parser_worker.py](parser_worker.py) · [analysis_engine.py](analysis_engine.py) · [matcher.py](matcher.py) | Bounded parsing with pypdf and defusedxml, text features and transparent scoring |
| [documents.py](documents.py) | A4 pagination, typography and PDF rendering |
| [src](src/) · [public](public/) | React workspaces, styles, Lucide icons and FORMA artwork |
| [browser](browser/) · [tools](tools/) | Playwright workflows and isolated performance measurements |

## Limits and local data

- Uploads accept up to 6 MiB, 15 PDF pages and 80,000 extracted characters. At least 20 readable words are needed. Scans require OCR elsewhere. Encrypted PDFs and some complex document layouts cannot be read reliably.
- DOCX extraction reads the main document body. Check tables, columns, headers and other nonstandard layouts manually. Export supports searchable A4 PDF up to eight pages. Unsupported font characters can prevent export.
- The local SQLite file at `%USERPROFILE%\AppData\Local\FORMA\private.sqlite` contains private text. Keep it out of shared folders and source control. The database is unencrypted. Your downloaded PDFs remain wherever you saved them.
- This application is intended for one trusted Windows computer. Keep it on loopback. There is no cloud synchronization or emailed password reset.

See [privacy and security](SECURITY.md), [verification and performance](docs/VERIFICATION.md), [development guidelines](CONTRIBUTING.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## License

Original FORMA code is available under the [MIT License](LICENSE). Dependencies, fonts and third-party materials retain their own terms. See the [third-party notices](THIRD_PARTY_NOTICES.md) before redistributing a bundle.
