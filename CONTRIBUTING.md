# Working on FORMA

Use the [Windows setup](README.md#quick-start-for-windows) and a separate Python environment. Keep local state out of the checkout. Use fictional names, sample text and addresses under example.org in fixtures.

## Check a change

Run these from the project root in Windows PowerShell. Set the interpreter to your existing environment. The example uses the clean-install location.

```powershell
$python = "$env:LOCALAPPDATA\FORMA-tools\.venv\Scripts\python.exe"
& $python -B -m pip check
& $python -B -m pytest -q -p no:cacheprovider
npm.cmd test
npm.cmd run build
& $python -B .\browser_check.py
& $python -B .\tools\measure.py
```

The build runs TypeScript checking and Vite. The browser tests use installed Google Chrome. Set `FORMA_CHROME` to its absolute executable path if it differs from the normal 64-bit Windows location. Run the browser wrapper so Playwright gets a disposable database, local port and output path. Leave `FORMA_EVIDENCE` unset unless saving synthetic captures to a dedicated folder outside the project.

The measurement script runs the loopback application with a temporary workspace, checks health, processes sample documents and validates persistence after a controlled restart. Its timing hooks are test-only. See [verification](docs/VERIFICATION.md) for interpretation.

## Review checklist

- Keep scoring decisions explainable. Version changed rules and retain the meaning of historical scores.
- Test owner isolation, invalid input and any newly introduced storage paths. Keep access checks on the server.
- Compare the builder preview with extracted PDF text and check long content, both themes, keyboard navigation and narrow screens.
- Review dependency changes against `requirements.txt`, `package-lock.json` and [third-party notices](THIRD_PARTY_NOTICES.md). Run `npm.cmd audit` and review release metadata for the exact Python versions.
- Inspect the file list before sharing changes. Exclude real uploads, private records, screenshots of actual users, environments, downloaded files and test output.
- Report security concerns [privately](SECURITY.md). Do not publish anything without the project owner's approval.
