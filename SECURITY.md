# FORMA security and privacy

## Intended use

Run `start.py` on a trusted Windows account. FORMA binds to IPv4 loopback and uses local HTTP. Keep it off shared networks, tunnels and public proxies. Anyone able to run programs as your Windows user may be able to access files or browser data. A separate FORMA account limits access through the app but cannot isolate users who can read the same files.

## Data lifecycle

| Information | Handling |
| --- | --- |
| Resume upload | The application passes bytes through memory and pipes to a temporary parser process. It stores the title, extracted text, detected terms and analysis. It does not archive the original upload. |
| Job posting | The submitted description, source analysis ID, skill evidence, scoring version and comparison are saved. |
| Draft | Entered text, layout choice and revision are saved. A change to an older revision is refused to prevent accidental overwrites. |
| Local account | Display name, email, password hash and session digests are stored in SQLite. No external account provider is used. |
| Browser | A session cookie and theme preference are local to the browser. Downloads are separate files under the user's control. |

The default file is `%USERPROFILE%\AppData\Local\FORMA\private.sqlite`. SQLite data is **unencrypted**. Use a private Windows profile and keep backups out of synced folders. If you supply `FORMA_HOME`, use an absolute, private, local directory. The application rejects paths within the project or containing OneDrive and rejects linked database paths. Path checks cannot detect every sharing or synchronization tool.

**To remove information**, use History for individual items. Removing an analysis also removes its linked matches. Settings offers password-confirmed account deletion, which removes sessions and saved records for that account. SQLite secure deletion is enabled on app connections. Deletion does not remove existing backups, original documents, browser downloads or operating-system copies. Sign out when finished.

## Controls and boundaries

- Passwords use Argon2id. Sessions use random tokens, SHA-256 digests in SQLite, an eight-hour lifetime and an HttpOnly, SameSite=Strict cookie. Sign-out invalidates the current session. The process throttles repeated failed authentication attempts.
- API access is checked against the session owner. A workspace marker helps the UI reject responses after an account switch. The service checks the exact Host, rejects cross-site browser requests and requires the local Origin and a custom header for mutations. It uses a same-origin content security policy, suppresses access logging and hides raw validation errors.
- The analyzer accepts one document at a time. It checks lengths and file structure, rejects encrypted PDFs, validates DOCX package details and uses defusedxml. The worker has a 12-second timeout and a sampled 256 MiB working-set limit. A process can briefly exceed a sampled limit. The worker uses the current Windows account and has no OS-level security isolation. Use documents from trusted sources.
- The app uses local resources. Browser extensions, backups and unrelated software are beyond its control. Avoid entering confidential information into issue reports, test fixtures or example files.

## Reporting a concern

Send a minimal reproduction privately to the maintainer using a fictional resume. Provide the affected screen, version and sanitized message. Never attach the live database, browser profile, cookies, raw request logs or a personal document. Do not use a public issue for sensitive details.
