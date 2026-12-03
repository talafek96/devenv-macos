"""Install and load per-user LaunchAgents (shared by setup modules)."""

from __future__ import annotations

import os


def ensure(ctx, label: str, plist_text: str, start: bool = False) -> None:
    """Write ~/Library/LaunchAgents/<label>.plist and make sure it's loaded.

    Reloads only when the plist changed or the job isn't loaded: a reload
    re-runs RunAtLoad, and `open -a` on an app that's already running pops its
    window (Maccy's history). With start, an unchanged loaded job is kicked
    once instead (to reopen an app setup just quit)."""
    agents = ctx.home_dir / "Library/LaunchAgents"
    agents.mkdir(parents=True, exist_ok=True)
    plist = agents / f"{label}.plist"
    changed = not plist.exists() or plist.read_text() != plist_text
    if changed:
        plist.write_text(plist_text)
    loaded = ctx.run("launchctl", "list", label, capture=True, check=False).returncode == 0
    if loaded and not changed:
        if start:
            ctx.run("launchctl", "kickstart", f"gui/{os.getuid()}/{label}", check=False)
        return
    ctx.run("launchctl", "unload", str(plist), check=False)
    ctx.run("launchctl", "load", "-w", str(plist), check=False)
