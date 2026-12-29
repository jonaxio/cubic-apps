# Contributing to HoloCubic Apps

[简体中文](CONTRIBUTING.zh-CN.md)　·　**English**

We welcome device reports, improvements and new Lua apps. Start with the app README and the [development conventions (Chinese)](AGENTS.md).

## Repository layout

Each app has its own directory. The following paths are relative to it.

| Directory | Contents |
| --- | --- |
| `package/` | Runtime files, including the entry point `main.lua` and metadata `app.info` |
| `artwork/` | Master images, provenance and intermediate assets |
| `tools/` | Asset conversion, preview and packaging scripts |
| `tests/` | Behavior, lifecycle, asset and packaging tests |
| `preview/` | Local browser preview, stills and animations |
| `dist/` | SD card ZIP and SHA-256 manifest |
| `docs/` | Build instructions, firmware interfaces and verification notes |

## Run the tests

Use Python 3.10 or newer. Run these commands from the repository root with the included assets.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r aquarium/tools/requirements.txt -r chiikawa/tools/requirements.txt
.venv/bin/python -m unittest discover -s aquarium/tests -v
.venv/bin/python -m unittest discover -s chiikawa/tests -v
```

[Little Ocean](aquarium/docs/development.md) composites scenes on the desktop. [Chiikawa](chiikawa/docs/development.md) renders in Lua and requires a Chinese font for desktop previews. Rebuild the font subset after changing Chinese text. Both build guides are in Chinese.

## Submit a change

- Use a lowercase directory for a new app. Match the Lua paths and ZIP prefix `apps/<app-id>/`. Update both language versions of the app catalog and README.
- Test state transitions and error handling. Regenerate and inspect previews for visual changes. For runtime changes, check the file list and rebuild the ZIP and checksum manifest.
- Describe what changed and how you checked it. Distinguish desktop tests, device API checks and hands-on display tests.
- Document asset sources and permissions. Keep settings, backups, raw logs, credentials and personal paths out of Git.

## Report a problem

Include the app and firmware versions, steps to reproduce, and what you expected and observed. For aquarium startup issues, include `mode` and `detail` from `startup.log`. Redact addresses, network names and personal information.
