# Cleanup Categories Reference

This reference helps classify scanned items. Classification is not permission to delete: every item still requires an exact path, impact explanation, and individual user confirmation.

## A. Installers and downloaded archives

Likely candidates:

- `~/Downloads/*.dmg`
- `~/Downloads/*.pkg`
- `~/Downloads/*.iso`
- `~/Downloads/*.zip`, `*.tar`, `*.tar.gz`

Check whether the app is installed and whether the file is the user's only copy. Do not assume every archive is disposable.

## B. Application containers and group containers

Relevant roots:

- `~/Library/Containers`
- `~/Library/Group Containers`

Container size alone says nothing about safety. The same app may keep caches, downloads, chat databases, drafts, account state, and ordinary files in different subdirectories.

Use these rules:

- Inspect the largest real files and directories inside the container before proposing removal.
- Prefer the application's built-in storage or cache controls.
- Do not classify `Data/Documents` as cache by default.
- Do not delete an entire container unless the user explicitly wants the application reset and understands that login state and local data will be lost.
- Check that `Data/Desktop`, `Data/Documents`, `Data/Downloads`, and similar entries are not symlinks to user directories before recursing.

Applications with high-risk local data include chat tools, note-taking apps, office suites, photo tools, video editors, music and video apps, and games with local saves.

## C. Regenerable caches

Common roots:

- `~/Library/Caches/<bundle-id>`
- `~/Library/Containers/<bundle-id>/Data/Library/Caches`
- Application-specific cache directories confirmed by that application's documentation or visible contents

Close the owning application first. Distinguish caches from downloaded media, offline content, logs needed for diagnosis, models, plugins, and user documents.

## D. Code-signing temporary copies

Likely paths:

- `/private/var/folders/*/*/C/com.apple.code_sign_clone`
- Application-specific `code_sign_clone` directories

These are usually temporary copies created during signing. Verify the exact resolved path and confirm that it is a `code_sign_clone` directory before deletion.

## E. Logs and diagnostics

Common roots:

- `~/Library/Logs`
- `/Library/Logs`
- `/private/var/log`

Logs can contain account identifiers, file paths, network details, or crash context. Do not publish them without review. Do not remove active system logs as routine cleanup; use the application's log-rotation controls when possible.

## F. User content and projects

Examples:

- `~/Movies`, `~/Pictures`, `~/Documents`, `~/Desktop`
- Video-editor draft directories
- Photo libraries
- Note databases
- Game saves

These are user content, not cache. Removal requires a strong impact warning and exact confirmation. Prefer moving valuable content to a backup destination instead of deleting it.

## G. macOS-managed storage

Treat these as system-managed unless the user explicitly asks for diagnosis and a safe procedure is verified:

- APFS local snapshots
- Time Machine data
- `~/Library/Mobile Documents` cloud placeholders
- Photos analysis databases
- Spotlight indexes
- Keychains and security data
- `/System`, `/Library`, and `/private/var/db`

They may appear under "System Data" but are often not ordinary deletable files.
