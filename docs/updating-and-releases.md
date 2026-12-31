# Updating and releases

## `plasma update`

```sh
plasma update --check   # report only: current and latest version (exit 0 = up to date, 10 = update available)
plasma update           # download, verify SHA-256 and replace the installed binary
```

`plasma update` asks the GitHub API for the latest release (`releases/latest`), picks the
`plasma-<version>-<target>` asset for this platform (`windows-x64`, `macos-arm64`, `macos-x64`,
`linux-x64`, `linux-arm64`), downloads the archive and `SHA256SUMS.txt` (following GitHub's `302`
redirect to the release-assets host, up to five hops), checks the SHA-256 (fail-closed), extracts the
archive with `tar` and swaps the binary (`plasma.old.exe` on Windows, removed on the next start). Dev
builds are never replaced. `PLASMA_UPDATE_REPO` (default `dareljohnson/plasma`) and
`PLASMA_GITHUB_API` override the source.
- **Automatic delivery:** an installed copy (from `install.ps1` / `install.sh`) checks the latest
  GitHub Release on startup and self-updates: download → SHA-256 check against `SHA256SUMS.txt`
  (fail-closed) → `tar -xf` → atomic swap of the binary (`plasma.old.exe` on Windows, removed on
  the next start). Set `PLASMA_AUTO_UPDATE=0` to disable. Dev builds are never replaced.
- **Manual:** `plasma update --check` prints current and latest version (exit 0 up to date,
  10 update available); `plasma update` downloads, verifies and replaces. `PLASMA_UPDATE_REPO`
  (default `dareljohnson/plasma`) and `PLASMA_GITHUB_API` override the source.
- **Release gate:** merging a PR never publishes a release. `ci.yml` runs check/lint/test on
  `ubuntu-24.04`, `windows-latest`, `macos-15` for PRs and `main`. `release.yml` runs only on a
  `v*` tag (or a manual dispatch with a tag that matches `version` in `package.blood`), builds
  `plasma-<ver>-{windows-x64,macos-arm64,macos-x64,linux-x64,linux-arm64}` archives plus `SHA256SUMS.txt`,
  and publishes them in the `release` job, which runs in the protected GitHub **Environment**
  `release`. Enable the gate once in the repo: Settings → Environments → `release` → Required
  reviewers → add yourself (then every publish waits for approval).
- **Grouping PRs and builds into a release:** each release collects the PRs merged between the
  previous release tag and this tag (plus any PR numbers named in the `pull_requests` input of a
  manual dispatch). They are listed in the release notes together with the build run, and
  `release-manifest.json` (attached to the release) records `tag`, `version`, `previous_tag`,
  `commit`, `builds` and `pull_requests` as data. A merged PR is therefore grouped into whichever
  release tag first includes it.
- **Release numbers:** every published release carries a version (the tag `vX.Y.Z`, matching
  `package.blood`) and a sequential **release number** `#N` (1-based in publication order; stable
  when a release is re-uploaded). It is shown in the release title (`Plasma v0.2.0 — Release #2`),
  as the heading of the release notes, and as `release_number` in `release-manifest.json`.
