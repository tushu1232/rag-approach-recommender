# Publishing to PyPI (trusted publishing)

Releases are built in GitHub Actions when you push a tag like `v0.1.1`. The **Publish to PyPI** job uses **OIDC trusted publishing** (no long-lived PyPI password in GitHub secrets).

## One-time setup on PyPI

1. Create a [PyPI](https://pypi.org) account if needed.  
2. Go to **[Publishing](https://pypi.org/manage/account/publishing/)** (account settings).  
3. Add a **pending trusted publisher** for this project:

   - **PyPI project name:** `rag-approach-recommender` (must match `pyproject.toml` `[project] name`, normalized).  
   - **Owner:** your GitHub user or organization (e.g. `tushu1232`).  
   - **Repository:** `rag-approach-recommender`.  
   - **Workflow name:** `release.yml`.  
   - **Environment:** `pypi` (must match the `environment: name: pypi` in the workflow).

4. Save. PyPI may require you to **create the project name** first; if the name is taken globally, you will need a different distribution name in `pyproject.toml`.

## One-time setup on GitHub

1. Open the repo on GitHub → **Settings** → **Environments**.
2. Create an environment named **`pypi`**.
3. Recommended: add **Deployment protection rules** (e.g. required reviewers) so tags cannot publish without approval.
4. Enable the workflow job: **Settings** → **Secrets and variables** → **Actions** → **Variables** → **New repository variable**:
   - Name: `PUBLISH_TO_PYPI`
   - Value: `true`  
   Until this is set, the **Publish to PyPI** job is skipped so tagged releases still produce a GitHub Release without failing CI.
5. Optional: restrict the `pypi` environment with deployment branches if your org requires it.

## Cut a release

1. Bump `version` in `pyproject.toml` and update `CHANGELOG.md`.  
2. Commit and push to `main`.  
3. Tag and push:

   ```bash
   git tag -a v0.1.1 -m "Release v0.1.1"
   git push origin v0.1.1
   ```

4. Watch **Actions** → **Release** workflow: tests → build → GitHub Release → PyPI publish.

## Troubleshooting

- **Publish job fails with “permission” or trusted publisher**: double-check PyPI pending publisher matches **exact** owner, repo, workflow filename, and environment name `pypi`.  
- **Name already taken on PyPI**: choose another `[project] name` and update badges/docs.  
- **Skip PyPI temporarily**: in GitHub, set the `pypi` environment to block all deployments, or remove the `publish-pypi` job in a fork (not recommended for upstream).

## Manual upload (fallback)

If you cannot use OIDC:

```bash
pip install build twine
python -m build
twine upload dist/*
```

Use a [PyPI API token](https://pypi.org/manage/account/token/) with minimal scope; prefer OIDC for CI when possible.
