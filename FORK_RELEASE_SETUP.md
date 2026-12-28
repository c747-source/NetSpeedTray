# Fork releases, updates and WinGet

This repository is a separate community fork of the upstream NetSpeedTray project. The fork's update
checker, release links and installer metadata use `c747-source/NetSpeedTray`. The Microsoft Store
integration is intentionally not part of this fork.

## Project identity and attribution

- **Original project:** NetSpeedTray was created by [Erez C137](https://github.com/erez-c137/NetSpeedTray). The upstream project and its original authorship must continue to be credited.
- **This fork:** `c747-source/NetSpeedTray` is independently developed and maintained by `c747-source`, with its own review process, changes, releases, update channel and package identity.
- **Credit fork-specific work accurately:** Commits, pull requests and release notes should identify changes made in this fork without suggesting that Erez C137 authored or endorsed them.
- **Preserve inherited attribution:** Do not remove upstream copyright notices, license terms, historical contributor references or attribution required by the GPLv3 license.
- **No implied affiliation:** Do not describe this fork as an official upstream edition or imply that Erez C137 participates in, approves or supports its development unless that is explicitly confirmed.

Suggested wording for project pages and release descriptions:

> NetSpeedTray was originally created by Erez C137. This is an independently maintained community fork by c747-source, with its own changes and releases. It is not an official upstream release and does not imply endorsement by the original developer.

## GitHub Releases and in-app updates

- Create releases only from tags that exactly match `src/netspeedtray/__init__.py` (`__version__`).
- The workflow accepts final tags such as `v2.2.4` and prerelease tags such as `v2.2.4-alpha.1`,
  `v2.2.4-beta.1` or `v2.2.4-rc.1`.
- A final release becomes the fork's `/releases/latest`; prereleases are not marked Latest.
- The update checker reads only `c747-source/NetSpeedTray`. It must never be pointed back to the
  upstream repository for releases or download assets.

## Required independent code-signing setup

The release workflow deliberately does **not** use the upstream project's SignPath project or
credentials. It expects this fork's own SignPath project and these names:

- Project slug: `netspeedtray-fork`
- Portable artifact configuration: `netspeedtray-fork-portable`
- Installer artifact configuration: `netspeedtray-fork-installer`
- Signing policy: `release-signing`
- Repository Actions secrets: `SIGNPATH_API_TOKEN` and `SIGNPATH_ORGANIZATION_ID`

Before applying for a free SignPath Foundation certificate, check the current
[SignPath Foundation OSS terms](https://signpath.org/terms). In particular, a fork must:

- Be visibly based on the upstream GitHub repository; upstream must publish signed builds, and the
  release branch being signed must be based on an upstream branch that is normally signed.
- Be actively maintained by the fork team, which must maintain the source files and build scripts
  being signed and review changes inherited from upstream.
- Already have been released in the form intended for signing. Ask SignPath whether the upstream
  release history is sufficient for this fork before deciding whether a separate unsigned preview is
  necessary. An unsigned preview is manual-download only: the existing in-app updater will correctly
  refuse it.
- Use multi-factor authentication for both GitHub and SignPath, and define the Authors, Reviewers and
  Approvers roles. Every release signing request requires manual approval.
- Publish a **Code signing policy** on the project home/release pages with SignPath's required
  attribution, the team roles and members, and the applicable privacy policy.

Do not remove or bypass the existing Authenticode, publisher-pin, bundle-manifest or SHA-256 checks to
make an unsigned package install. Approval by SignPath is not guaranteed. The current workflow checks
for this fork's own secrets before starting and never falls back to the upstream project's credentials.
See the [SignPath project setup guide](https://docs.signpath.io/projects).

Until this fork's own signing configuration is approved, configured and tested, the release workflow
must not be used to publish a production installer or portable package.

## WinGet

The WinGet package identifier intended for this fork's manifest is:

```text
c747-source.NetSpeedTray
```

One-time setup:

1. Fork [microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs) under the same GitHub account
   (`c747-source`). The automation expects the fork at `c747-source/winget-pkgs`.
2. Create a **classic** GitHub Personal Access Token with `public_repo` and `workflow` scopes.
   Fine-grained tokens are not supported by the WinGet Releaser action.
3. Save it as repository Actions secret `WINGET_TOKEN`.
4. Submit the first `c747-source.NetSpeedTray` manifest to the
   [WinGet Community Repository](https://github.com/microsoft/winget-pkgs) and wait until it is
   accepted. The automated releaser needs an existing manifest/version as its base.
5. Only after the first package is accepted, add repository Actions variable
   `WINGET_PUBLISH_ENABLED` with value `true`. Stable releases will then prepare WinGet updates
   automatically; prereleases are excluded.

The token is never stored in source code. The WinGet Releaser action creates a pull request against
Microsoft's community manifest repository. See the
[WinGet Releaser setup and requirements](https://github.com/marketplace/actions/winget-releaser).

## Repository support settings

GitHub currently reports Issues and Discussions as disabled for this fork. Enable them in the
repository settings before advertising issue templates or discussion links. Until then, use pull
requests for proposed fixes and improvements.

## Not included

The Microsoft Store submission workflows have been removed from this fork. No Store product ID,
Store listing or Store publishing credentials are used.
