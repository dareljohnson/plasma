# Closing issues when a release completes

`close-on-release.yml` runs on the `release: published` event (i.e. after the gated release in
`release.yml` is approved and published):

- every issue that a grouped PR closes (`Closes #N` / `Fixes #N` in the PR body, via GitHub's
  `closingIssuesReferences`) is closed with reason `completed`;
- every open issue in the milestone named like the release tag (e.g. `v0.2.0`) is closed, and
  that milestone is closed afterwards;
- each closed issue gets a comment linking the published release.

Merging a PR closes nothing; only publishing the release does. Keep a release's user stories and
features in its milestone (or write `Closes #N` in the PR body) so they are closed with the release.
