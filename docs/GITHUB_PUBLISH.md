# Publish the repository from Windows PowerShell

The ZIP already contains one correctly named repository root. Do not upload the manuscript or Supporting Information: neither is included.

## New GitHub repository (GitHub CLI)

1. Install Git for Windows and the GitHub CLI if they are not already available. Open PowerShell.
2. Extract the ZIP, then go into the extracted `database-provenance-materials-ml` folder.
3. Run the release checker (recommended before public release):

```powershell
python -m pip install numpy pandas openpyxl pymupdf
python .\scripts\check_release.py
```

4. Authenticate to GitHub and prepare the first commit:

```powershell
gh auth login
git init -b main
git add -A
git status --short
git commit -m "Publish code, frozen results and reproducibility materials"
```

5. Create the new remote repository and push the current folder:

```powershell
gh repo create Asgari-research/database-provenance-materials-ml --public --source . --remote origin --push
```

Choose a different repository owner if `Asgari-research` is not the account authenticated with `gh`.

## Without the GitHub CLI

Create an empty public GitHub repository named `database-provenance-materials-ml`. **Do not** tick GitHub's options to generate a README, `.gitignore` or licence, because they are already supplied. From the extracted folder run:

```powershell
git init -b main
git add -A
git commit -m "Publish code, frozen results and reproducibility materials"
git remote add origin https://github.com/Asgari-research/database-provenance-materials-ml.git
git push -u origin main
```

GitHub will ask for an authenticated credential method; a GitHub account password is not accepted for ordinary Git HTTPS authentication. Use the browser credential manager, GitHub CLI or a suitable personal access token.

## Subsequent updates

Inside the **already-cloned Git repository**, copy in the new files, review changes (`git status`, `git diff --stat`), then commit and push:

```powershell
git add -A
git commit -m "Refresh scientific source data and documentation"
git push origin main
```

If you already created a remote repository with commits, clone it first. Do not blindly run `git init` in a separate directory and force-push over shared history.

## Verification after upload

Visit the repository's Code tab and check that `results/figures/main/`, `results/figures/si/`, `results/source_data/publication/`, `results/source_tables/` and `results/provenance/` are present. `.gitignore` intentionally keeps publication `.parquet`, `.pkl.gz`, `.xlsx` and `.pdf` files tracked.
