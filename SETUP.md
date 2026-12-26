# Maintain IL-CYBER

This is the live GitHub profile README repository for **Israel-Limma**. GitHub displays the root README.md on the public profile because the public repository's name matches the username.

## Visual assets

- `assets/hologram-header.svg`: original Roman-style circular name hologram.
- `assets/command-center.svg`: operator information, cybersecurity learning modules, and active learning channels.
- `assets/credential-*.svg`: clickable credential and social links.
- `assets/achievements-header.svg` and `assets/achievement-*.svg`: six unique earned training badges from the public Credly wallet, with individual links and issue dates. Duplicate RH124 entries are displayed once. These are course/training badges, not claims of passing separate professional certification exams.
- `assets/technical-stack.svg`: technologies studied or used in coursework and authorized labs; not a certification or proficiency claim. The embedded Skill Icons artwork is MIT-licensed; see `assets/skill-icons-LICENSE.txt`.
- `assets/project-showcase-header.svg` and `assets/project-ilcyber.svg`: showcase the live IL-CYBER profile project. The default portfolio repository is not featured.
- `assets/github-stats.svg`: public repository, star, follower, and contribution counts.
- `assets/contribution-snake.svg`: calendar data and animated cyan snake.
- `assets/browse-repositories.svg` and `assets/cyber-footer.svg`: repository access and closing panel.

## Update the daily data

Open the repository's **Actions** tab, choose **Generate contribution snake**, and use **Run workflow** on the default branch. This scheduled daily workflow updates the public contribution calendar and profile statistics with the built-in GitHub Actions token, then commits changed SVGs. The GitHub statistics step is allowed to fail independently, so a statistics failure does not prevent the calendar from updating. The placeholder or last successful stats card remains if the API is unavailable. No additional personal access token should be needed. Check Actions logs if a refresh fails.

## Customize

- Credly links to Israel Limma's public badge wallet (https://www.credly.com/users/israel-limma/badges/credly). Replace the generic Microsoft Learn link with a verified public profile URL when available.
- Update the technology stack and learning modules as real experience grows; identify planned vs. completed work honestly.
- The six module rings start at a manually chosen 5% baseline, not an assessed skill score. Increase the corresponding labeled percentage and arc in `assets/learning-modules.svg` and its embedded copy `assets/command-center.svg` only as the operator reports real progress; update the accessible descriptions and README alt text as well. The ring arc's first dash length is `2 × π × 29 × percentage / 100` SVG units.
- Add cards linking to real public projects as you build them, without publishing restricted workplace details.
- The graphics are standalone SVGs without JavaScript or external image loads. Animation display depends on the browser or GitHub renderer; the static frames still show the designs.

Preview live at https://github.com/Israel-Limma.
