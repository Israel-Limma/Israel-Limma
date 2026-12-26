# Install IL-CYBER on your GitHub profile

The profile package is designed for **Israel-Limma/Israel-Limma**, the special public repository GitHub uses to display a profile README.

## 1. Create or open the profile repository

1. Sign into GitHub as **Israel-Limma**.
2. Open https://github.com/new.
3. Set the repository name to **Israel-Limma** exactly, matching your username.
4. Select **Public**.
5. If a repository of that name already exists, use it instead. Back up any existing README and assets before replacing them.
6. Create the repository.

## 2. Upload the package

Extract the ZIP. Open the extracted `IL-CYBER-GitHub-Profile` folder, then upload its CONTENTS to the repository root, not the folder itself.

Your repository should contain:

```
README.md
SETUP.md
assets/
    hologram-header.svg
    command-center.svg\n    credential-credly.svg\n    credential-microsoft.svg\n    credential-linkedin.svg\n    credential-github.svg\n    browse-repositories.svg\n    operator-intelligence.svg
    learning-modules.svg
    knowledge-acquisition.svg
    contribution-snake.svg
    cyber-footer.svg
scripts/
    generate_contribution_snake.py
.github/
    workflows/
        contribution-snake.yml
```

No software installation is necessary if you use GitHub's website. Use **Add file > Upload files** to upload the files and asset folders. If the browser does not upload the hidden `.github` folder, use **Add file > Create new file**, enter `.github/workflows/contribution-snake.yml` in the filename, paste the included workflow content, and commit it. Ensure the script is in `scripts/generate_contribution_snake.py` and the README is named exactly `README.md` at the repository root.

## 3. Generate the real contribution animation

1. In the profile repository, open **Actions**.
2. Select **Generate contribution snake** in the workflow list.
3. Choose **Run workflow**, using the default branch.
4. Wait for the run to finish. The workflow requests the public GitHub contribution calendar and commits a generated SVG to `assets/contribution-snake.svg`.
5. Reload https://github.com/Israel-Limma.

The workflow is scheduled daily and uses the built-in GitHub Actions token; no personal access token is included or needed for the intended public contribution query. It needs permission to write contents of this repository. If the workflow reports a permission error, check repository **Settings > Actions > General > Workflow permissions** and organizational restrictions. Do not make a private token public or paste one into the README. If branch protection prevents direct automated commits, adjust the workflow to use an authorized branch or review process.

The initial contribution graphic intentionally says the feed is awaiting its first update. It never displays fabricated contribution history. The workflow was validated locally and its first manually dispatched run completed successfully in this repository.

## 4. Customize your profile

- Replace the generic Credly and Microsoft Learn links in README.md with your own verified public URLs. Your verified LinkedIn profile link is already included.
- The profile currently states that your minor is Marketing. If you also want another declared minor displayed, update the operator panel and its alt text accordingly.
- Update the planned modules to reflect actual learning progress. Avoid claiming proficiency or credentials you have not earned.
- If a browser or GitHub renderer doesn't animate an SVG, it will still show a static circular hologram and the starting frame of the panels.
- GitHub may restrict the layout of a README; these graphics do not use JavaScript, remote scripts, external fonts, or external image assets. The dark command-center graphic and credential cards remain dark regardless of the visitor's theme. The header's Roman lettering is vectorized so it is independent of installed fonts.

## 5. Preview

Open the repository's README on GitHub. You can also open any SVG directly in a modern browser to view its animation. Uploading this package does not require a website host.

Enjoy building IL-CYBER.
