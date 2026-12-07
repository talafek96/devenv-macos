# Karabiner keymap — Windows-feel keyboard layer

This is the reference for the Karabiner-Elements keymap in
[`karabiner.json`](./karabiner.json) (that file is the source of truth; this doc
summarizes it). The goal is a **Windows-style muscle memory** on macOS: `Ctrl`
does what `Cmd` does, the Windows key drives window/launcher actions, and an
external PC keyboard's modifiers sit where a Mac user expects.

Deployed by the `dotfiles` module, which links the whole `~/.config/karabiner`
folder here (so edits made in Karabiner's settings land in this file), and only
active when Karabiner is installed (opt-in: `DEVENV_KARABINER=1`). Reload after edits:

```bash
launchctl kickstart -k "gui/$(id -u)/org.pqrs.service.agent.Karabiner-Console-User-Server-v3"   # 17.0+ (16.x: no -v3)
```

## Conventions used below

- **`Ctrl+X`** means the physical Ctrl key — Karabiner rewrites these to the Mac
  `Cmd` equivalent, so Windows habits (`Ctrl+C`, `Ctrl+S`, …) just work.
- **`Win`** = the Windows/⊞ key. On an external PC keyboard it is remapped to
  **Option (⌥)** (see modifier swap below), and several `Win`+key combos are
  captured here for window management and launching.
- Many rules are **context-scoped**: excluded in the terminal (Ghostty), in
  remote-desktop apps (Jump, RustDesk, Windows App), or limited to browsers — noted per row.
- The modifier swap is **external keyboards only** (`device_unless
  is_built_in_keyboard`); the built-in MacBook keyboard is never remapped.

## Modifiers & base

| Keys | Action | Notes |
|---|---|---|
| Win → Option, Alt → Command | Swap ⌘/⌥ | External keyboards only; puts ⌘ next to the spacebar |
| Caps Lock | Disabled (does nothing) | |
| Cmd+Q | Blocked (no accidental quit) | Not in Jump |
| Physical Cmd+W | Blocked | Globe+W still closes; not in Jump |

## Input source (language)

| Keys | Action | Notes |
|---|---|---|
| Cmd+Shift (hold ⌘, tap Shift) | Switch input source (⌃⌥Space) | All keyboards; ⌘+Shift+key stays a normal shortcut |

## Windows-style editing

| Keys | Action |
|---|---|
| Ctrl+C / Ctrl+V / Ctrl+X | Copy / Paste / Cut |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| Ctrl+S / Ctrl+N | Save / New |
| Ctrl+A | Select All |
| Ctrl+F / Ctrl+G | Find / Find Next |
| Ctrl+W | Close (not in terminal) |
| Ctrl+T | New tab (browsers, Finder, any tabbed app) |
| Ctrl+B / Ctrl+I / Ctrl+U | Bold / Italic / Underline |

Ctrl+Shift+N also works (→ ⌘⇧N, e.g. incognito window), because the Ctrl+N rule
passes Shift through. All of these are off in terminals and Jump Desktop.

**VS Code / Cursor:** Ctrl+S, Ctrl+N, Ctrl+G, Ctrl+T and Ctrl+B are *not*
remapped there, so they reach the integrated terminal untouched — zellij's
default keys (Ctrl+G unlock, Ctrl+T tab, Ctrl+N resize, Ctrl+S scroll, Ctrl+B
tmux) keep working when zellij runs inside VS Code. Use ⌘S / ⌘N / … in the
editor instead (on the external keyboard that's Alt+S, since Alt = ⌘). Ctrl+P,
Ctrl+O, Ctrl+H and Ctrl+Q are deliberately never remapped anywhere, for the same
reason.

## Caret & word navigation

| Keys | Action | Notes |
|---|---|---|
| Left Ctrl+(Shift+)← / → | Move / select by word | |
| Ctrl+(Shift+)Home / End | Document start / end | |
| Right Option (MacBook) / Right Ctrl (external) + ← / → | Line / document start / end | Not terminal or Jump |
| Right Option / Right Ctrl + ↑ / ↓ | Document top / bottom | Not terminal or Jump |
| Ctrl+Backspace | Delete word backward | Not Ghostty/Jump |
| Ctrl+Delete | Delete word forward | Not Ghostty/Jump |

The "line start/end" key is whichever modifier sits right next to the arrow
keys: **Right Option** on the MacBook keyboard, **Right Ctrl** on an external PC
keyboard. **Left Ctrl** + arrows is word jump. All of these keep working with
Caps Lock on.

## Window management & launching

| Keys | Action | Notes |
|---|---|---|
| Win+← / → | Snap left / right half | |
| Win+↑ / ↓ | Toggle maximize / restore | |
| Win+L | Lock screen (⌃⌘Q) | |
| Win+. | Emoji & Symbols (⌃⌘Space) | Not in Jump |
| Win+E | Open Finder at home | Not Ghostty/Jump |
| Win (tapped alone) | Apps launcher (Start-key feel) | Not in Jump |
| Alt+F4 | Quit app (⌘Q) | Not in Jump |

> Fuller window snapping (thirds, corners, displays) is handled by **Vorssaint**
> with Rectangle-style `⌃⌥`+key shortcuts — see the main README.

## Terminal (Ghostty)

| Keys | Action |
|---|---|
| Right Option / Right Ctrl + ← / → | Line start / end (Ctrl+A / Ctrl+E) |
| Right Option / Right Ctrl + ↑ / ↓ | Page up / down |
| Right Option / Right Ctrl + Shift+↑ / ↓ | Line up / down |

## Finder

| Keys | Action |
|---|---|
| Delete | Move to Trash (⌘⌫) |

## Browser

| Keys | Action | Notes |
|---|---|---|
| Ctrl+L | Focus address bar (⌘L) | |
| Ctrl+D | Bookmark page (⌘D) | |
| Ctrl+Shift+T | Reopen closed tab | |
| Ctrl+Click | Open link in new tab (⌘Click) | |
| Ctrl+R / fn+F5 | Reload (⌘R) | Plain F5 stays Brightness |
| Ctrl+1 … Ctrl+9 | Jump to tab 1…9 (⌘1…9) | |
| Ctrl+= / Ctrl+- / Ctrl+0 | Zoom in / out / reset | |
| Cmd+N / Cmd+Shift+N | Option+N / Option+Shift+N | Edge only (extension quirk) |

## Remote sessions (Jump Desktop, RustDesk, Windows App)

Remote-desktop apps are treated alike: every rule that is "not in Jump" is also
off in RustDesk (`com.carriez.rustdesk`) and Windows App / Remote Desktop
(`com.microsoft.rdc.macos`), so keys like Win, Alt+F4 and Ctrl+C reach the
remote Windows machine untouched. Inside them the modifiers use a different
scheme so shortcuts pass through correctly (Alt+Tab is Left Command+Tab, which
macOS then never sees as its own app switcher):

| Physical key | Sends |
|---|---|
| Left Command | Alt (left_option) |
| Left Option | Win (left_command) |
| Right Command | Alt (right_option) |
| Right Option | Ctrl (right_control) |
