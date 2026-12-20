# FORMA verification report

The final review reused the existing Windows installation. All application writes during the review used fictional fixtures in isolated databases. The normal database was inspected separately in read-only mode. This report covers pre-publication tests.

## Test results

| Check | Result | Evidence |
| --- | --- | --- |
| Python and API | 11 passed in 7.08 s | Sessions, access controls, uploads, scoring, parser limits, drafts, PDF round trips, deletion and storage |
| Frontend | 5 passed | Filename handling, preserved binary upload, download, error privacy and session expiry |
| TypeScript and Vite | Passed | Type check and production output. Vite finished in 2.04 s |
| Playwright on local Chrome | 4 distinct scenarios passed | Isolated app, one worker, actual requests and files |
| Database | Passed | Existing schema version 1, integrity OK, zero foreign-key violations, unchanged file hash across read-only inspection |
| Runtime | Passed | Duplicate launch refused, two clean exits and successful sign-in after restart |
| Dependency review | Passed the recorded checks | Python environment consistency and artifact metadata, npm audit and license inventory |

The first browser run passed three scenarios and stopped one at an ambiguous template selector. An exact accessible combobox locator resolved it. That scenario passed in 17.2 seconds, retaining the template and save assertions. The mobile session scenario was then expanded and passed again in 4.5 seconds. These are distinct test counts across targeted runs. There were no unresolved failures. A Python test-client deprecation warning and a bundler warning about a Lucide module directive remain.

## Tested workflows

- Registered a local user, signed out, signed back in and changed theme. A wrong password retained the test account and cleared the confirmation input. Correct confirmation deleted the fixture account. The old session then received HTTP 401. This page flow made no external HTTP(S) requests observed by Playwright.
- Authored a resume, waited for autosave, downloaded a searchable PDF, uploaded three prior editions and the download, checked the live score trend, reopened a draft, saved a profile change and removed an analysis with linked matches.
- Selected each of the six templates, moved between workspaces, duplicated a draft and handled an invalid file. Python tests compared each page's extracted PDF lines with the shared preview commands for all six multi-page templates and checked page counts and bounds.
- Reopened a comparison whose source was the oldest of 22 analyses. Loaded older records, verified unique choices and rescored the selected source. Mixed required and preferred clauses were verified separately.
- Exercised all seven workspaces at 1364 × 722, 768 × 768 and 320 × 640 CSS pixels for overflow. Captured a 1440 × 960 desktop session and a 390 × 844 dark mobile view. Checked Escape and focus return in the navigation drawer and keyboard access to chart points. These are browser viewports, not physical phone tests.
- Tested invalid hosts and origins, stale workspace markers, sign-out, expired sessions, cross-account reads and writes, revision conflicts, unsupported characters, malformed files, a macro-bearing DOCX and upload size limits. Forced a low parser memory threshold to check termination and recovery without exhausting RAM.

The [screenshot set](screenshots/) contains synthetic examples. The browser download in the revision workflow was 73,954 bytes. No test PDF or runtime database is included.

## Performance on the development laptop

The 8 GB Windows machine reported 7.31 GiB usable, with 2.28 GiB available when the benchmark started. [The benchmark](../tools/measure.py) used a temporary local database, the application launcher, startup readiness checks and controlled Uvicorn shutdown. It recorded interpreter and parser process IDs and used a loopback HTTP client. Browser memory was measured separately.

| Measurement | Initial run | Restart |
| --- | ---: | ---: |
| Process launch to ready | 8.155 s | 8.104 s |
| Launcher and server working set at readiness | 64.96 MiB | 64.75 MiB |
| Windows server process peak working set | 93.14 MiB | 93.11 MiB |
| Launcher and server working set at end | 66.59 MiB | 65.47 MiB |
| Overview median, 20 requests | 5.97 ms | 7.24 ms |
| Overview p95, 20 requests | 6.89 ms | 8.09 ms |

| Single synthetic operation | Elapsed |
| --- | ---: |
| Export 73,614-byte PDF | 22.07 ms |
| Analyze PDF | 479.24 ms |
| Analyze DOCX | 176.63 ms |
| Compare job skills | 25.29 ms |

The highest sampled parser working set was **28.25 MiB**. The launcher, server and parser together peaked at **95.62 MiB** during parsing, sampled about every 20 ms. These peaks occur at different times. After restart, the test account retained two analyses, a draft and a match. The saved PDF analysis text was identical and the test database passed both SQLite checks.

A separate mobile account workflow sampled the dedicated headless Chrome processes 33 times. Peak summed private bytes were **383.19 MiB** and peak summed working set was **477.99 MiB**. Working sets can double-count shared pages. Neither browser number includes the test runner or Python service. Private bytes measure committed private memory, not exclusively physical RAM. These measurements do not establish total system usage, worst-case document performance or a speedup over a previous version.

## Corrections from the audit

- The Windows virtual environment could spawn a separate interpreter behind a small launcher process. The memory guard now monitors the interpreter doing the parsing, and the test verifies its actual process ID.
- DOCX tabs and line breaks separate adjacent words. Matching distinguishes mixed priorities in one line. Previous saved results retain their scoring version.
- Older matches remain editable even when their source is beyond the first 20 analyses. Invalid inputs and failed loads clear outdated results. Duplicate drafts and mobile navigation received focused checks.
- Mutations require the local origin. Upload titles stay out of URLs. Error messages avoid reflecting raw request payloads. The API checks analysis ownership again before committing a comparison.

## Dependency and release boundaries

The existing Python 3.11 environment passed `pip check`. The review matched all 33 pinned artifact hashes to non-yanked release files and found no active advisories in the checked PyPI version metadata. npm audit reported zero known vulnerabilities. The [inventory](../THIRD_PARTY_NOTICES.md) includes 73 npm lock entries, including optional platform packages. These checks cover the reviewed versions and available metadata only.

The local tests do not cover a fresh installation on a second computer, a hosted GitHub workflow, independent penetration testing, a full accessibility audit, every document producer or every browser. The original code is covered by the [MIT License](../LICENSE). Review third-party redistribution terms before packaging binaries. See [development instructions](../CONTRIBUTING.md) for reproducible commands.
