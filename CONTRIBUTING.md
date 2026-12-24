# Contributing to devenv-macos

Thanks for helping. Changes reach `main` only through a pull request that
passes CI and gets the owner's review.

## Getting access

- **Collaborators** (write access): push a branch straight to this repo, then
  open a PR. Ask @talafek96 for an invite, then accept it from the email or
  from <https://github.com/talafek96/devenv-macos/invitations>.
- **Everyone else**: fork the repo (`gh repo fork talafek96/devenv-macos --remote`),
  push to your fork and open the PR from there. The branch rules below apply
  only to branches in this repo, but following them in a fork is appreciated.

Sign in once with `gh auth login` (HTTPS) or set up an SSH key. GitHub no
longer accepts account passwords for `git push`.

## Branch names

New branches in this repo must start with one of these prefixes, or the push
is rejected (`GH013 … Cannot create ref due to creations being restricted`):

| Prefix | Use it for | Rules |
|---|---|---|
| `usr/<you>/<topic>` | Your own work: features and fixes. **Use this one.** | None. Push and force-push freely |
| `pub/<topic>` | Shared branches several people build on | PR + 1 approval + CI, no force-push |
| `pvt/<topic>` | Long-lived personal branches | No force-push, no deletion |

`<you>` is your GitHub username or first name, lowercase, e.g.
`usr/gil/prompt-git-status-throttle`.

Already committed on a branch with another name? Push it under a valid name.
Nothing needs to be redone:

```bash
git push -u origin HEAD:usr/<you>/<topic>
```

## Workflow

```bash
git switch -c usr/<you>/<topic>     # from an up-to-date main
# ...make your change...
make check                           # the same checks CI runs
git commit -am "zshrc: run git status at most once a second in the prompt"
git push -u origin HEAD
gh pr create --fill                  # PR into main
```

## What a PR needs before merging

- **CI green**: both checks, `Shellcheck + Python lint` and `Syntax check`,
  run on every PR. `make check` runs the same checks locally, plus a few more.
- **Up to date with `main`**: if `main` moved on, click **Update branch** on
  the PR, or rebase:
  `git fetch origin && git rebase origin/main && git push --force-with-lease`.
  `main` keeps a linear history, so PRs land as a squash or a rebase, never
  as a merge commit.
- **Owner approval**: @talafek96 is the code owner of everything
  (`.github/CODEOWNERS`), so every PR needs his review. Pushing new commits
  after an approval asks for a fresh one.

## Making changes

- How setup works, its modules and the opt-in flags: [README.md](README.md),
  under *Architecture*. A new setup step is a new file in `devenv/modules/`.
- Keep everything **idempotent**: running `./setup.sh` twice must change
  nothing the second time.
- Keep shared files portable: no machine-specific paths, hosts, accounts or
  secrets. Personal settings belong in the untracked private files described
  in the README's *Private config* section (`~/.zsh_aliases`,
  `~/.zshrc_private`, `config.private.kdl`, `settings.private.plist`).
- Update the README when you change what setup does.
- Commit messages: `area: what changed`, in the imperative, e.g.
  `vorssaint: keep Muse running when its last window closes`.
