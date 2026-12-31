# Yoisaki Scoop bucket

Scoop manifests for [Teleaf](https://github.com/YoisakiKnd/teleaf), [NakuruMusic](https://github.com/YoisakiKnd/NakuruMusic), [NotionQuill](https://github.com/YoisakiKnd/NotionQuill), [congminal](https://github.com/YoisakiKnd/congminal), and [DMMGameBrowser](https://github.com/YoisakiKnd/DMMGameBrowser). Application binaries are hosted in each project's GitHub Releases.

## NakuruMusic

NakuruMusic is a YouTube Music terminal client. Its built-in audio player is the default; mpv is optional and can be selected in the app's Settings page.

```powershell
scoop bucket add yoisaki https://github.com/YoisakiKnd/scoop-bucket
scoop install yoisaki/nakuru-music
nakuru-music
```

To use mpv, install it separately and press `,` in NakuruMusic to open Settings:

```powershell
scoop install mpv
```

The `nakuru-music.json` manifest includes Scoop version checking and update metadata. Each published version must use the verified release hash.

## Teleaf (`teleaf` & `teleaf-tui`)

Scoop metadata for [Teleaf](https://github.com/YoisakiKnd/teleaf). Starting with `v0.5.0`, Teleaf is published as two separate Scoop packages sharing the same local account directory (`tg-tui`):

- **`teleaf`** (`bucket/teleaf.json`): Native Windows desktop GUI client (`teleaf.exe` + Start Menu shortcut `Teleaf`), featuring native high-DPI rendering, built-in animated sticker decoders (GIF / APNG / WebP / TGS / WebM), continuous audio bar, profile/group management, folder rule editor, privacy & security center, local PBKDF2 passcode lock, and up to 4 hot-switched accounts.
- **`teleaf-tui`** (`bucket/teleaf-tui.json`): Standalone terminal TUI client (`teleaf-tui.exe`), zero GUI dependencies, designed for keyboard-driven terminal workflows, Sixel/Kitty/iTerm2/character inline media, and WinRT/OSC notifications.

Application binaries and source code live in the main project; this repository contains only the manifests, documentation and update workflow.

## Install

```powershell
scoop bucket add teleaf https://github.com/YoisakiKnd/scoop-bucket

# Native desktop GUI client (teleaf.exe + Start Menu shortcut)
scoop install teleaf/teleaf
teleaf --check

# Standalone terminal TUI client (teleaf-tui.exe)
scoop install teleaf/teleaf-tui
teleaf-tui --check
```

## Update

```powershell
scoop update
scoop update teleaf
scoop update teleaf-tui
```

If you previously added the main `YoisakiKnd/teleaf` repository as the `teleaf` bucket, switch its URL without uninstalling the app:

```powershell
scoop bucket rm teleaf
scoop bucket add teleaf https://github.com/YoisakiKnd/scoop-bucket
scoop update teleaf
```

Removing a bucket does not remove installed applications or Telegram account data.

## Automatic manifest updates

The **Sync Teleaf release** workflow checks the main project's latest stable GitHub Release hourly. It verifies both Windows archive URLs (`teleaf-<version>-windows-x86_64.zip` and `teleaf-tui-<version>-windows-x86_64.zip`) and SHA-256 digests against `SHA256SUMS` and the GitHub asset digests, then commits `bucket/teleaf.json` and `bucket/teleaf-tui.json` if changed. Prereleases are excluded. No personal access token is required: the workflow writes only to this repository with its own `GITHUB_TOKEN`.

GitHub may delay scheduled runs or disable schedules for inactive repositories. Maintainers can enable and manually run the workflow from **Actions → Sync Teleaf release → Run workflow** after a new release.

## Release maintenance policy

Every stable Teleaf release must update the main project and this bucket using the verified release manifest. Since 2026-10-04, the publisher's policy no longer requires creating or updating release pull requests in Mythos-404/eimer; existing pull requests remain unchanged unless separately requested. Record release and bucket synchronization results in the main project's release report.

This repository was renamed from `YoisakiKnd/scoop-teleaf` to `YoisakiKnd/scoop-bucket`. The old URL redirects; existing buckets continue to work.

Teleaf and this bucket's update scripts use the MIT license. Bundled third-party libraries retain their own licenses.

## NotionQuill

[NotionQuill](https://github.com/YoisakiKnd/NotionQuill) (轻羽) is a thin shell around Notion's own web app: the window is ours, the page inside is Notion's, so every feature is present because none of them are reimplemented. What is left out is the outer layer — no bundled browser engine, no Node, no updater.

```powershell
scoop bucket add yoisaki https://github.com/YoisakiKnd/scoop-bucket
scoop install yoisaki/notionquill
```

The manifest installs the portable `notionquill.exe` from `notionquill-<version>-windows-x86_64.zip` and adds a Start Menu shortcut. The same release also carries a normal NSIS installer (`NotionQuill_<version>_x64-setup.exe`) for people who prefer that; Scoop does not use it. NotionQuill runs on the Microsoft Edge WebView2 runtime, which ships with Windows 10 and 11 by default.

`checkver` / `autoupdate` read the new version's hash from the release's `SHA256SUMS`, the same way `teleaf.json` and `nakuru-music.json` do. The **Test NotionQuill manifest** workflow installs it on Windows whenever the manifest changes.

## congminal

A native Windows terminal emulator with tabs, split panes, SSH/SFTP, Git, monitoring, and notifications.

```powershell
scoop bucket add yoisaki https://github.com/YoisakiKnd/scoop-bucket
scoop install yoisaki/congminal
congminal --version
```

Windows x86_64, Windows 10 1809+. The manifest extracts the versioned release directory, creates a command shim and Start Menu shortcut, and keeps `congminal-ssh-helper.exe` beside the main executable. No Rust toolchain or extra runtime package is installed. SSH requires a separately available system client; SFTP needs OpenSSH 8.7+ with askpass support. User configuration remains in `%APPDATA%\congminal`, outside Scoop's version directories.

`checkver` follows stable GitHub Releases. `autoupdate` updates both the archive URL and extraction directory and reads the hash from that archive's `.sha256` asset. The **Sync congminal release** workflow applies the same update hourly (or when run manually) without a personal access token: it rewrites only the version, archive URL, hash, extraction directory and license link, after the `.zip.sha256` file and the GitHub asset digest agree. Prereleases, older versions and a changed checksum for an already published version are rejected and leave the previous manifest intact. After an update it starts the **Test congminal manifest** workflow, which performs a real Scoop install, checks the main executable and helper, tests the command shim and checksum, and uninstalls it. congminal uses GPL-3.0-only; its third-party font retains SIL OFL 1.1.

## DMMGameBrowser

[DMMGameBrowser](https://github.com/YoisakiKnd/DMMGameBrowser) is a low-memory, portable, multi-tab desktop browser for DMM & FANZA web games (C++20 core + CEF 158 with built-in H.264/AAC codecs, built-in split proxy, shell stripping, and E2E encrypted cookie sync).

```powershell
scoop bucket add yoisaki https://github.com/YoisakiKnd/scoop-bucket
scoop install yoisaki/dmmgamebrowser
```

The manifest persists `data/` automatically across `scoop update` so all SQLite game entries, isolated profiles, cookies, IndexedDB caches, and screenshots stay portable with zero `AppData` clutter.
