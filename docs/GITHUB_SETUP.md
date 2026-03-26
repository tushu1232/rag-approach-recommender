# GitHub: create the repository, push, and trigger v0.1.0

This project ships with **CI** (tests on every push/PR) and **Release** (build + GitHub Release on version tags).

## 1. Create an empty repository on GitHub

1. Open [github.com/new](https://github.com/new).
2. **Repository name:** `rag-approach-recommender` (or your choice).
3. Choose **Public** or **Private**.
4. **Do not** add a README, `.gitignore`, or license (this repo already has them).
5. Click **Create repository**.

Copy the **HTTPS** or **SSH** remote URL GitHub shows (e.g. `https://github.com/<you>/rag-approach-recommender.git`).

## 2. Push this codebase from your machine

From the project root (where `pyproject.toml` lives):

```bash
git init
git branch -M main
git add -A
git status   # review
git commit -m "chore: initial import v0.1.0"
git remote add origin https://github.com/<YOU>/rag-approach-recommender.git
git push -u origin main
```

Replace `<YOU>` and the URL with yours.

## 3. Tag the first release (triggers Release workflow)

Version **0.1.0** is declared in `pyproject.toml`. Create an annotated tag and push it:

```bash
git tag -a v0.1.0 -m "Release v0.1.0 — RAG approach recommender"
git push origin v0.1.0
```

What happens next:

- **CI** (`.github/workflows/ci.yml`) already ran on `main` after the first push.
- **Release** (`.github/workflows/release.yml`) runs on the tag: tests again, builds **sdist + wheel**, uploads them to a **GitHub Release** for `v0.1.0`.

Check **Actions** and **Releases** on the GitHub repo.

## 4. Optional: GitHub CLI (`gh`)

If you install [GitHub CLI](https://cli.github.com/), you can create the remote repo from the terminal:

```bash
gh auth login
gh repo create rag-approach-recommender --public --source=. --remote=origin --push
git push -u origin main
git tag -a v0.1.0 -m "Release v0.1.0"
git push origin v0.1.0
```

## 5. After publishing: fix the changelog link

In `CHANGELOG.md`, replace `YOUR_GITHUB_USER_OR_ORG` in the `[0.1.0]` link with your real GitHub user or organization.

## PyPI (not enabled by default)

Publishing to **PyPI** needs a separate trusted-publishing or token setup. The first release is **GitHub Releases + install from git**. To add PyPI later, see [packaging.python.org](https://packaging.python.org/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/).
