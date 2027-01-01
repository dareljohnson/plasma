# Updating and releases

## Updating an installed copy

```sh
plasma update --check   # report only: current and latest version (exit 0 = up to date, 10 = update available)
plasma update           # download, verify SHA-256 and replace the installed binary
```

`plasma update` asks the GitHub API for the latest release (`releases/latest`), picks the
`plasma-<version>-<target>` asset for this platform (`windows-x64`, `macos-arm64`, `macos-x64`,
`linux-x64`, `linux-arm64`), downloads the archive and `SHA256SUMS.txt` (following GitHub's `302`
redirect to the release-assets host, up to five hops), checks the SHA-256 (fail-closed), extracts the
archive with `tar` and swaps the binary. A connection failure or an interrupted transfer is retried
up to 3 times, and a failed step reports the underlying cause (e.g. `download failed: could not
reach <url>: …`, `could not replace <path>: …`). Dev builds are never replaced. `PLASMA_UPDATE_REPO`
(default `dareljohnson/plasma`) and `PLASMA_GITHUB_API` override the source.

On Windows the running executable cannot be overwritten, so the current `plasma.exe` is renamed to
`plasma.exe.old` before the new binary is put in place; when a stale `.old` from an earlier update is
still locked (an older plasma is still running from it), the binary is renamed to a unique
`plasma.exe.old.<n>` instead and the update still succeeds — if putting the new binary in place
fails, the old one is restored. Old binaries (`plasma.exe.old` and `plasma.exe.old.<n>`) are
removed on a later start once they are no longer in use.

An update also carries the current Plasma icon (#222): the `plasma.ico` in the release archive is
copied over the stable `<Root>\plasma.ico` that `install.ps1` points the Start Menu shortcut at
(and over the `<Root>\<version>\plasma.ico` copies that older installers pinned the shortcut to),
so the Start Menu icon follows the release without reinstalling.

- **Automatic delivery:** an installed copy (from `install.ps1` / `install.sh`) checks the latest
  GitHub Release on startup and self-updates with the same download → SHA-256 check against
  `SHA256SUMS.txt` (fail-closed) → `tar -xf` → atomic swap of the binary. Set
  `PLASMA_AUTO_UPDATE=0` to disable.
- **Polling in the TUI (#237, #265):** while the TUI is idle (no turn running, no dialog open) it
  polls `releases/latest` every `PLASMA_UPDATE_POLL_SECONDS` (default 900 = 15 minutes; `0` turns
  the poll off). When a newer release is found on an installed copy Plasma alerts you first —
  the transcript shows `update: vX.Y.Z is available — downloading in the background; Plasma will
  ask before restarting` — then downloads, verifies and puts the binary in place, and adds
  `update: vX.Y.Z installed — restart when you are ready (/restart, or press Enter when asked)`
  (update notices are drawn in the warn colour); the status bar shows `update ready vX.Y.Z ·
  /restart`. Plasma never restarts on its own: once the session is idle (no running turn, no
  dialog, empty prompt, nothing queued) an **Update ready — restart Plasma?** dialog asks —
  `Enter` restarts into the new binary and resumes the conversation (exactly like `/restart`),
  `Esc` keeps working and does not ask again this session (use `/restart` when ready). A typed
  prompt is never lost to a restart. Failures are silent and never break the session; dev builds
  are never polled; `PLASMA_AUTO_UPDATE=0` disables the poll together with the startup check.
- **From the TUI:** `/update` runs the same check/download/verify/replace and echoes the result in
  the transcript — `plasma 0.2.x is already up to date` or `plasma: updated to vX.Y.Z (restart to
  use it)`, or the error line. `/restart` then closes the TUI, relaunches the app with the same
  arguments (replacing `--cwd` and `--resume` with the current workspace and session) and resumes
  the conversation, so the replaced binary is the one that runs. See [Interactive TUI](tui.md).

## The release gate

Merging a PR never publishes a release.

- `ci.yml` runs `blood check`, `blood lint` and `blood test` on `ubuntu-24.04`, `windows-latest`
  and `macos-15` for PRs and `main`, checks the README release pill against `package.blood`, checks
  that `CHANGELOG.md` has a `## [vX.Y.Z] - YYYY-MM-DD` section for the current version, and builds
  the binary.
- `release.yml` runs only on a `v*` tag (or a manual dispatch with a tag that matches `version` in
  `package.blood`). It builds `plasma-<ver>-{windows-x64,macos-arm64,macos-x64,linux-x64,linux-arm64}`
  archives plus `SHA256SUMS.txt`, and publishes them in the `release` job, which runs in the
  protected GitHub **Environment** `release`. Enable the gate once in the repo: Settings →
  Environments → `release` → Required reviewers → add yourself (then every publish waits for
  approval).
- `close-on-release.yml` closes the release's issues and milestone when the release is published —
  see [Closing issues when a release completes](closing-issues.md).

## Grouping PRs and builds into a release

Each release collects the PRs merged between the previous release tag and this tag (plus any PR
numbers named in the `pull_requests` input of a manual dispatch). They are listed in the release
notes together with the build run, and `release-manifest.json` (attached to the release) records
`tag`, `version`, `previous_tag`, `commit`, `builds` and `pull_requests` as data. A merged PR is
therefore grouped into whichever release tag first includes it.

To group issues into a release, put them in the milestone named after the tag (e.g. `v0.2.38`). The
release PR that prepares the version bump also inserts the CHANGELOG section from the merged PR
titles. The maintainer helper scripts (`PrepareRelease.ps1`: milestone, version bump across the
package, CHANGELOG section, release PR; `ApproveRelease.ps1`: re-point the tag, wait for the builds
and approve the gate) live outside this repository.

## Release numbers

Every published release carries a version (the tag `vX.Y.Z`, matching `package.blood`) and a
sequential **release number** `#N` (1-based in publication order; stable when a release is
re-uploaded). It is shown in the release title (`Plasma v0.2.38 — Release #39`), as the heading of
the release notes, and as `release_number` in `release-manifest.json`.
