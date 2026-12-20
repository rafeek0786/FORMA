# Third-party software

FORMA uses these packages under their respective terms. This inventory records the pinned Windows Python environment and npm lock entries, including development tools and optional platform binaries. A lock entry does not imply that a binary is installed or shipped.

## Browser bundle

Keep the upstream notices with any redistributed bundle. The copies here are from the installed packages.

* [React](docs/licenses/react.txt), [React DOM](docs/licenses/react-dom.txt) and [Scheduler](docs/licenses/scheduler.txt) use the MIT license.
* [Lucide React](docs/licenses/lucide-react.txt) includes ISC and MIT notices for the icons.

The PDF generator uses fonts installed on the Windows machine. Font files are excluded from this source tree. Review font embedding terms for any distribution of generated documents.

## Python

The [hash-locked requirements](requirements.txt) include test and measurement tools. The table uses package metadata with short labels for longer license text. Consult each installed distribution for its full notices.

| Distribution | Version | License |
|---|---|---|
| annotated-doc | 0.0.7 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| argon2-cffi | 25.1.0 | MIT |
| argon2-cffi-bindings | 26.2.0 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| cffi | 2.1.1 | MIT-0 |
| charset-normalizer | 3.5.3 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| colorama | 0.4.6 | BSD License |
| defusedxml | 0.7.1 | PSFL |
| fastapi | 0.168.0 | MIT |
| h11 | 0.16.0 | MIT |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpx | 0.29.0 | BSD-3-Clause |
| idna | 3.22 | BSD-3-Clause |
| iniconfig | 2.3.1 | MIT |
| opentelemetry-api | 1.46.1 | Apache-2.0 |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| pillow | 13.0.0 | MIT-CMU |
| pluggy | 1.7.0 | MIT |
| psutil | 7.2.2 | BSD-3-Clause |
| pycparser | 3.12 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| Pygments | 2.21.0 | BSD-2-Clause |
| pypdf | 7.3.1 | BSD-3-Clause |
| pytest | 9.2.0 | MIT |
| reportlab | 5.1.3 | BSD (ReportLab license.txt) |
| starlette | 1.10.0 | BSD-3-Clause |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| uvicorn | 0.56.0 | BSD-3-Clause |

## JavaScript and build tools

Source of versions and license identifiers is [package-lock.json](package-lock.json). The four browser packages above supply code for the interface. Other entries include development, test, type and platform dependencies.

| Package | Version | Declared license |
|---|---|---|
| @jridgewell/resolve-uri | 3.1.3 | MIT |
| @jridgewell/sourcemap-codec | 1.6.0 | MIT |
| @jridgewell/trace-mapping | 0.3.31 | MIT |
| @oxc-project/types | 0.161.0 | MIT |
| @playwright/test | 1.66.0 | Apache-2.0 |
| @rolldown/binding-android-arm-eabi | 1.4.0 | MIT |
| @rolldown/binding-android-arm64 | 1.4.0 | MIT |
| @rolldown/binding-darwin-arm64 | 1.4.0 | MIT |
| @rolldown/binding-darwin-x64 | 1.4.0 | MIT |
| @rolldown/binding-freebsd-x64 | 1.4.0 | MIT |
| @rolldown/binding-linux-arm-gnueabihf | 1.4.0 | MIT |
| @rolldown/binding-linux-arm64-gnu | 1.4.0 | MIT |
| @rolldown/binding-linux-arm64-musl | 1.4.0 | MIT |
| @rolldown/binding-linux-ppc64-gnu | 1.4.0 | MIT |
| @rolldown/binding-linux-s390x-gnu | 1.4.0 | MIT |
| @rolldown/binding-linux-x64-gnu | 1.4.0 | MIT |
| @rolldown/binding-linux-x64-musl | 1.4.0 | MIT |
| @rolldown/binding-openharmony-arm64 | 1.4.0 | MIT |
| @rolldown/binding-wasm32-wasi | 1.4.0 | MIT |
| @rolldown/binding-win32-arm64-msvc | 1.4.0 | MIT |
| @rolldown/binding-win32-x64-msvc | 1.4.0 | MIT |
| @rolldown/pluginutils | 1.1.2 | MIT |
| @types/chai | 5.2.3 | MIT |
| @types/deep-eql | 4.0.2 | MIT |
| @types/estree | 1.0.11 | MIT |
| @types/react | 19.3.3 | MIT |
| @types/react-dom | 19.3.0 | MIT |
| @vitest/mocker | 5.1.2 | MIT |
| @vitest/spy | 5.1.2 | MIT |
| assertion-error | 2.0.1 | MIT |
| chai | 6.3.0 | MIT |
| csstype | 3.2.4 | MIT |
| detect-libc | 2.1.2 | Apache-2.0 |
| es-module-lexer | 2.3.2 | MIT |
| estree-walker | 3.0.3 | MIT |
| expect-type | 1.4.0 | Apache-2.0 |
| fdir | 6.5.0 | MIT |
| fsevents | 2.3.3 | MIT |
| lightningcss | 1.33.0 | MPL-2.0 |
| lightningcss-android-arm64 | 1.33.0 | MPL-2.0 |
| lightningcss-darwin-arm64 | 1.33.0 | MPL-2.0 |
| lightningcss-darwin-x64 | 1.33.0 | MPL-2.0 |
| lightningcss-freebsd-x64 | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm-gnueabihf | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm64-gnu | 1.33.0 | MPL-2.0 |
| lightningcss-linux-arm64-musl | 1.33.0 | MPL-2.0 |
| lightningcss-linux-x64-gnu | 1.33.0 | MPL-2.0 |
| lightningcss-linux-x64-musl | 1.33.0 | MPL-2.0 |
| lightningcss-win32-arm64-msvc | 1.33.0 | MPL-2.0 |
| lightningcss-win32-x64-msvc | 1.33.0 | MPL-2.0 |
| lucide-react | 1.91.0 | ISC |
| magic-string | 1.4.5 | MIT |
| nanoid | 3.3.20 | MIT |
| napi-windows-process-start-time | 0.1.0 | MIT |
| obug | 3.0.0 | MIT |
| picocolors | 1.1.1 | ISC |
| picomatch | 4.0.7 | MIT |
| playwright | 1.66.0 | Apache-2.0 |
| playwright-core | 1.66.0 | Apache-2.0 |
| postcss | 8.5.35 | MIT |
| react | 19.3.1 | MIT |
| react-dom | 19.3.1 | MIT |
| rolldown | 1.4.0 | MIT |
| scheduler | 0.28.0 | MIT |
| source-map-js | 1.3.0 | BSD-3-Clause |
| std-env | 4.3.0 | MIT |
| tinybench | 6.2.5 | MIT |
| tinyexec | 1.5.1 | MIT |
| tinyglobby | 0.2.17 | MIT |
| typescript | 5.9.3 | Apache-2.0 |
| vite | 8.4.2 | MIT |
| vitest | 5.1.2 | MIT |
| why-is-node-running | 3.2.1 | MIT |

## Release review

Before redistributing dependencies, check the corresponding artifacts, bundled components and notices, including the files covered by MPL-2.0. The [MIT License](LICENSE) covers the original FORMA code. Dependencies and third-party materials retain their own licenses. This source release references the packages by version and does not redistribute their binaries or source trees.
