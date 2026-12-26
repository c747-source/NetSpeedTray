# Fork releases, updates and WinGet

This repository is a separate community fork of the upstream NetSpeedTray project. The fork's update
checker, release links and installer metadata use `c747-source/NetSpeedTray`. The Microsoft Store
integration is intentionally not part of this fork.

## GitHub Releases and in-app updates

- Create releases only from tags that exactly match `src/netspeedtray/__init__.py` (`__version__`).
- The workflow accepts final tags such as `v2.2.4` and prerelease tags such as `v2.2.4-alpha.1`,
  `v2.2.4-beta.1` or `v2.2.4-rc.1`.
- A final release becomes the fork's `/releases/latest`; prereleases are not marked Latest.
- The update checker reads only `c747-source/NetSpeedTray`. It must never be pointed back to the
  upstream repository for releases or download assets.

## Required independent code-signing setup

The release workflow deliberately does **not** use the upstream project's SignPath project or
credentials. Before publishing a production release:

1. Configure your own SignPath project for this fork. The workflow expects project slug
   `netspeedtray-fork`.
2. Create artifact configurations named `netspeedtray-fork-portable` and
   `netspeedtray-fork-installer`.
3. Create or select a signing policy named `release-signing`.
4. Add these repository **Actions secrets** to `c747-source/NetSpeedTray`:
   - `SIGNPATH_API_TOKEN`
   - `SIGNPATH_ORGANIZATION_ID`
5. Ensure the signing workflow is configured for this repository and its release builds, then run a
   signed test release and confirm that the updater accepts both the installer and portable package.

Before requesting a free SignPath Foundation certificate, prepare for its additional fork rules:

- The fork must be visibly based on the upstream GitHub repository; upstream must publish signed builds, and the branch being signed must be based on an upstream branch that is normally signed.
- The fork team must maintain all source files and build scripts it signs, actively maintain the project, and review changes to inherited upstream code.
- The project must already have been released in the form intended for signing. The first public fork build may therefore need to be a clearly labeled unsigned preview; the current in-app updater will correctly refuse it.
- Enable multi-factor authentication for both GitHub and SignPath, and define the Authors, Reviewers and Approvers roles. Every release signing request requires manual approval.
- The project home/release pages must contain a **Code signing policy** with SignPath's required attribution, the team roles and members, and the applicable privacy policy.

 Do not remove or bypass those checks to make an unsigned package install. SignPath Foundation
has eligibility requirements for forks, including visible fork provenance, upstream signed releases
and review/maintenance obligations; approval is not guaranteed. See the
[SignPath Foundation OSS terms](https://github.com/SignPath/fdn-website/blob/main/docs/terms.md) and
[SignPath project setup guide](https://docs.signpath.io/projects).

SignPath Foundation requires the project to have already been released in the form that will be
signed, so the first public fork build may need to be an explicitly labeled unsigned preview with
manual download only. The existing in-app updater will correctly refuse that unsigned build. Do not
announce it as a production release; only a later build with the fork's own approved signing setup
and passing verification can become the normal update channel.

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
