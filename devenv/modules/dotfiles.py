"""Dotfile symlinking, git config, and private config.

Symlinks are created from the repo's dotfiles/ into $HOME. The repo can live
anywhere — paths are resolved from the repo location at run time.
"""

from __future__ import annotations

import os
import subprocess
from datetime import datetime
from pathlib import Path

from devenv import launchagents, zellij_config
from devenv.modules import Module

# zellij's config.kdl is built from the repo's config plus the untracked
# ~/.config/zellij/config.private.kdl (see devenv/zellij_config.py). This agent
# rebuilds it whenever either source changes or zellij's Settings screen saves.
_ZELLIJ_WATCH_LABEL = "com.devenv.zellij-config"
_ZELLIJ_WATCH_PLIST = """\
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.devenv.zellij-config</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/python3</string><string>{script}</string></array>
  <key>WatchPaths</key>
  <array><string>{shared}</string><string>{private}</string><string>{target}</string></array>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>{log}</string>
  <key>StandardErrorPath</key><string>{log}</string>
</dict>
</plist>
"""

# ── Dotfile map ─────────────────────────────────────────────
# Key:   path under dotfiles/   Value: target path in $HOME (usually with leading dot)
DOTFILES: dict[str, str] = {
    "zshrc": ".zshrc",
    "inputrc": ".inputrc",
    # Shared, repo-managed shell aliases (sourced by ~/.zshrc before the
    # personal, untracked ~/.zsh_aliases).
    "zsh_aliases": ".zsh_aliases_shared",
    # zellij's config.kdl is generated, not linked (see _write_zellij_config).
    "config/ghostty/config": ".config/ghostty/config",
    # The whole folder, not just karabiner.json: Karabiner saves by replacing
    # the file, which turns a file symlink into a plain copy (Karabiner's docs
    # recommend linking the folder). Its backups/assets there are gitignored.
    "config/karabiner": ".config/karabiner",
    # VS Code user settings (not a dotfile — macOS App Support path).
    "vscode/settings.json": "Library/Application Support/Code/User/settings.json",
}

# Symlinks that are only created when their feature is opted in. Keyed by the
# DOTFILES source path → a predicate over the Context.
_OPTIN_DOTFILES = {
    "config/karabiner": lambda ctx: ctx.karabiner_enabled,
}

# ── Private config template ─────────────────────────────────
_ZSHRC_PRIVATE_TEMPLATE = """\
# ~/.zshrc_private — machine-specific, NOT tracked in devenv-macos.
# Sourced at the very end of ~/.zshrc. Edit freely.

# ── Aliases ─────────────────────────────────────────────────
# alias work-vpn='...'

# ── Functions ───────────────────────────────────────────────
# portforward() { ssh -L $1:localhost:$1 user@host; }

# ── Environment variables / API keys ───────────────────────
# export SOME_API_KEY='...'

# ── Conda / Mamba ───────────────────────────────────────────
# Paste the output of `conda init zsh` here if you use conda.

# ── GNU coreutils (optional) ────────────────────────────────
# If you `brew install coreutils` and prefer GNU ls/grep with LS_COLORS:
# alias ls='gls --color=auto'
# alias grep='ggrep --color=auto'

# ── zellij auto-attach (optional) ───────────────────────────
# if command -v zellij >/dev/null 2>&1 && [[ -z "$ZELLIJ" ]]; then
#     zellij attach main -c
# fi
"""

# ── Personal aliases template ───────────────────────────────
_ZSH_ALIASES_TEMPLATE = """\
# ~/.zsh_aliases — PERSONAL, machine-local aliases. NOT tracked in devenv-macos.
# Sourced by ~/.zshrc AFTER the shared ~/.zsh_aliases_shared, so anything here
# overrides the repo's shared aliases. Put personal / work / host-specific
# aliases here.

# alias k='kubectl'
# alias gp='git push'
"""

# ── Git config settings (applied via `git config --global`) ─
_GIT_SETTINGS: dict[str, str] = {
    "init.defaultBranch": "main",
    "core.editor": "vim",
    "core.autocrlf": "input",
    "core.pager": "less -FRX",
    "pull.rebase": "true",
    "push.default": "current",
    "push.autoSetupRemote": "true",
    "fetch.prune": "true",
    "diff.colorMoved": "default",
    "merge.conflictstyle": "diff3",
}

_GIT_ALIASES: dict[str, str] = {
    "alias.lg": "log --oneline --graph --decorate -20",
    "alias.st": "status -sb",
    "alias.co": "checkout",
    "alias.br": "branch",
    "alias.cm": "commit",
    "alias.last": "log -1 HEAD --stat",
    "alias.unstage": "reset HEAD --",
}


class DotfilesModule(Module):
    name = "dotfiles"
    description = "Symlink dotfiles, apply git config, create private config"
    order = 30

    def run(self, ctx) -> None:
        self._link_dotfiles(ctx)
        self._write_zellij_config(ctx)
        self._apply_gitconfig(ctx)
        self._create_private_config(ctx)
        self._create_personal_aliases(ctx)

    # ── symlinks ────────────────────────────────────────────

    def _link_dotfiles(self, ctx) -> None:
        for src_name, dst_rel in DOTFILES.items():
            predicate = _OPTIN_DOTFILES.get(src_name)
            if predicate is not None and not predicate(ctx):
                ctx.info(f"Skipping {dst_rel} (opt-in — set DEVENV_KARABINER=1 "
                         "to enable the Karabiner keymap)")
                continue

            src = ctx.dotfiles_dir / src_name
            dst = ctx.home_dir / dst_rel

            if not src.exists():
                ctx.warn(f"Source not found: {src} — skipping")
                continue

            try:
                if dst.is_symlink() and dst.resolve() == src.resolve():
                    ctx.ok(f"{dst} -> {src} (already linked)")
                    continue

                if dst.exists() or dst.is_symlink():
                    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
                    backup = dst.with_name(f"{dst.name}.devenv-backup.{stamp}")
                    ctx.warn(f"Backing up {dst} -> {backup}")
                    dst.rename(backup)

                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.symlink_to(src)
                ctx.ok(f"{dst} -> {src}")
            except OSError as exc:
                ctx.err(f"Failed to link {dst}: {exc}")
                continue

    # ── zellij config ───────────────────────────────────────

    def _write_zellij_config(self, ctx) -> None:
        if zellij_config.ensure_private():
            ctx.ok(f"Created {zellij_config.PRIVATE} (your personal zellij settings, e.g. theme)")
        try:
            moved, _, backup = zellij_config.apply()
        except OSError as exc:
            ctx.err(f"zellij config not written: {exc}")
            return
        if moved:
            ctx.ok(f"Moved zellij Settings-screen options to {zellij_config.PRIVATE.name}: "
                   + ", ".join(moved))
        if backup:
            ctx.warn(f"Backed up a hand-made {zellij_config.TARGET} -> {backup}")
        log = ctx.home_dir / "Library/Logs/devenv-zellij-config.log"
        launchagents.ensure(ctx, _ZELLIJ_WATCH_LABEL, _ZELLIJ_WATCH_PLIST.format(
            script=Path(zellij_config.__file__).resolve(), shared=zellij_config.SHARED,
            private=zellij_config.PRIVATE, target=zellij_config.TARGET, log=log))
        ctx.ok(f"{zellij_config.TARGET} built from the repo config + "
               f"{zellij_config.PRIVATE.name} (rebuilt on save; log: {log})")

    # ── git config ──────────────────────────────────────────

    def _apply_gitconfig(self, ctx) -> None:
        if not ctx.has_command("git"):
            ctx.warn("git not found — skipping git config")
            return

        for key, val in {**_GIT_SETTINGS, **_GIT_ALIASES}.items():
            subprocess.run(["git", "config", "--global", key, val], check=False)

        # gh credential helper. Use the resolved absolute path so git works from
        # GUI apps that don't inherit Homebrew's PATH.
        gh_path = ctx.command_output("which", "gh") or "gh"
        for host in ("https://github.com", "https://gist.github.com"):
            key = f"credential.{host}.helper"
            subprocess.run(["git", "config", "--global", "--unset-all", key],
                           check=False, capture_output=True)
            subprocess.run(["git", "config", "--global", "--add", key, ""], check=False)
            subprocess.run(["git", "config", "--global", "--add", key,
                            f"!{gh_path} auth git-credential"], check=False)

        # Prompt for name/email if missing (interactive terminals only).
        for key, prompt in [
            ("user.name", "Git user name: "),
            ("user.email", "Git email: "),
        ]:
            r = subprocess.run(["git", "config", "--global", key],
                               capture_output=True, text=True)
            if r.returncode != 0 or not r.stdout.strip():
                if os.isatty(0):
                    val = input(f"\n{prompt}").strip()
                    if val:
                        subprocess.run(["git", "config", "--global", key, val], check=False)
                else:
                    ctx.warn(f"git {key} not set (non-interactive — set manually)")

        name = subprocess.run(["git", "config", "--global", "user.name"],
                              capture_output=True, text=True).stdout.strip()
        ctx.ok(f"Git config applied (user: {name or '<not set>'})")

    # ── private config ──────────────────────────────────────

    def _create_private_config(self, ctx) -> None:
        path = ctx.home_dir / ".zshrc_private"
        if path.exists():
            ctx.ok(f"{path} already exists — skipping")
            return
        path.write_text(_ZSHRC_PRIVATE_TEMPLATE)
        ctx.ok(f"Created {path} (edit with your private config)")

    # ── personal aliases ────────────────────────────────────
    # Untracked, machine-local alias file. Sourced by ~/.zshrc AFTER the shared
    # ~/.zsh_aliases_shared, so anything here overrides the repo's aliases.
    def _create_personal_aliases(self, ctx) -> None:
        path = ctx.home_dir / ".zsh_aliases"
        if path.exists():
            ctx.ok(f"{path} already exists — skipping")
            return
        path.write_text(_ZSH_ALIASES_TEMPLATE)
        ctx.ok(f"Created {path} (your personal, untracked aliases)")
