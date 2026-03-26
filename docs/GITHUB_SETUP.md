# GitHub: repository, CI/CD, releases, and branch rules

This project ships with **CI** (tests on push/PR), **Release** (GitHub Release + optional **PyPI** on version tags), and **Dependabot**.

## 1. Create an empty repository on GitHub

1. Open [github.com/new](https://github.com/new).
2. **Repository name:** `rag-approach-recommender` (or your choice).
3. Choose **Public** or **Private**.
4. **Do not** add a README, `.gitignore`, or license (this repo already has them).
5. Click **Create repository**.

Copy the **HTTPS** or **SSH** remote URL (e.g. `https://github.com/<you>/rag-approach-recommender.git`).

## 2. Push this codebase from your machine

From the project root (where `pyproject.toml` lives):

```bash
git init
git branch -M main
git add -A
git status   # review
git commit -m "chore: initial import"
git remote add origin https://github.com/<YOU>/rag-approach-recommender.git
git push -u origin main
```

Replace `<YOU>` and the URL with yours.

## 3. Tag a release (triggers the Release workflow)

The **version** must match `pyproject.toml` (e.g. `0.1.1` → tag `v0.1.1`):

```bash
git tag -a v0.1.1 -m "Release v0.1.1"
git push origin v0.1.1
```

What happens next:

- **CI** (`.github/workflows/ci.yml`) runs on pushes to `main` / PRs.
- **Release** (`.github/workflows/release.yml`) runs on the tag: tests → build **sdist + wheel** → **GitHub Release** with artifacts.
- **PyPI** publish runs only if repository variable **`PUBLISH_TO_PYPI`** is set to **`true`** and PyPI trusted publishing is configured — see [PYPI_SETUP.md](PYPI_SETUP.md).

Check **Actions** and **Releases** on the GitHub repo.

## 4. Optional: GitHub CLI (`gh`)

```bash
gh auth login
gh repo create rag-approach-recommender --public --source=. --remote=origin --push
git push -u origin main
git tag -a v0.1.1 -m "Release v0.1.1"
git push origin v0.1.1
```

## 5. Branch protection (recommended for `main`)

In the repo: **Settings** → **Branches** → **Add rule** for `main`:

- Require a pull request before merging (optional for solo maintainers).
- **Require status checks to pass** before merging — add the **`test`** job from **CI** (name may appear as `test (ubuntu-latest, 3.12)` etc.; pick the checks you want required).
- **Require branches to be up to date** before merging (optional).
- Do not allow force pushes (recommended).

This keeps `main` aligned with the same tests that run in CI.

## 6. Issue templates and Dependabot

- Issue forms live under `.github/ISSUE_TEMPLATE/`.
- Dependabot opens weekly PRs for **pip** and **GitHub Actions** (`.github/dependabot.yml`).

## 7. Changelog and repo URL

Release links in [CHANGELOG.md](../CHANGELOG.md) use the canonical GitHub owner in this fork (`tushu1232`). If you **transfer** the repository, update those URLs and any badges in `README.md`.
