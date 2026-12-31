# PyPI publishing guide

Current package: `python-calculation-suite`, version `4.0.0`.

## 1. Build only (no PyPI account required)
Pushes to relevant source files on main run Python package distribution checks automatically. In GitHub Actions, open [Python package distribution](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/pypi-publish.yml), then download `python-distributions` (wheel and source archive) and `distribution-checksums` from a successful run. Checks include build, Twine metadata validation, clean wheel install and smoke tests.

A manual run with `publish=false` is also safe. It does not request a PyPI identity token or publish anything.

## 2. One-time owner setup (not performed by this repository)
Create and secure your own account on https://pypi.org/. Use the official [pending trusted publisher setup](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) from the account's [Publishing page](https://pypi.org/manage/account/publishing/).

Enter these exact fields:

| Field | Value |
|---|---|
| PyPI project name | `python-calculation-suite` |
| Owner | `cavusogluercument` |
| Repository name | `pythoncalculationapplication` |
| Workflow name | `pypi-publish.yml` |
| Environment name | `pypi` |

In GitHub Settings → Environments, configure `pypi` to allow main only. Where available, enable maintainer approval before publication. Do not grant an external contributor permission to publish. Use OIDC; do not paste a password or long-lived token into source files, issues or Actions logs.

Pending publisher setup does not reserve the PyPI name. Check the name and your ownership before triggering publishing. If an unrelated package already exists, choose a different name and update metadata/workflow/docs before proceeding.

## 3. Manual release
After confirming ownership and successful build artifacts, go to Actions → Python package distribution → Run workflow, choose main, set `publish=true`, and enter the exact version `4.0.0`. Publication runs only with that explicit choice and only after the same run passes validation. No release is uploaded on push. PyPI does not allow replacing an uploaded filename/version; if a version already exists do not overwrite it.

After a successful run verify the actual PyPI project page and install the published version in a clean environment. Do not advertise a PyPI installation command, downloads, or adoption until verified.

The package version remains 4.0.0; this does not replace or retag the prior Windows desktop release. The wheel provides the library and CLI, not the desktop installer.
