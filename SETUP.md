# Maintain IL-CYBER

This is the live GitHub profile README repository for **Israel-Limma**. GitHub displays the root README.md on the public profile because the public repository's name matches the username.

## Visual assets

- `assets/hologram-header.svg`: original Roman-style circular name hologram.
- `assets/command-center.svg`: operator information, cybersecurity learning modules, and active learning channels.
- `assets/credential-*.svg`: clickable credential and social links.
- `assets/achievements-header.svg` and `assets/achievement-*.svg`: original six unique earned training badges from the public Credly wallet. Additional public badges are generated in `assets/synced-badges/`. Duplicate badge titles from the same issuer and issue date are displayed once. Training badges are not claims of passing separate professional certification exams.
- `assets/technical-stack.svg`: technologies studied or used in coursework and authorized labs; not a certification or proficiency claim. The embedded Skill Icons artwork is MIT-licensed; see `assets/skill-icons-LICENSE.txt`.
- `assets/project-showcase-header.svg` and `assets/project-ilcyber.svg`: showcase the live IL-CYBER profile project. Additional opted-in public projects are generated in `assets/synced-projects/`. The default portfolio repository is not featured.
- `assets/github-stats.svg`: public repository, star, follower, and contribution counts.
- `assets/contribution-snake.svg`: calendar data and animated cyan snake.
- `assets/browse-repositories.svg` and `assets/cyber-footer.svg`: repository access and closing panel.

## Update the daily data

Open the repository's **Actions** tab, choose **Generate contribution snake**, and use **Run workflow** on the default branch. This scheduled daily workflow updates the public contribution calendar, profile statistics, public Credly badges, and explicitly selected public GitHub projects, then commits changed graphics and README blocks. The schedule is 12:17 UTC (2:17 a.m. Hawaiʻi time); GitHub may delay scheduled runs. Each optional refresh runs independently. No additional personal access token is needed. Check the individual Actions steps if a refresh fails.

### Add a future badge or project

- **Credly:** Accept your badge and make it public in your Credly wallet. The daily workflow reads the public, unofficial Credly badge JSON feed; this endpoint is not guaranteed to remain available. On an error or unexpectedly empty feed, it keeps the last successful snapshot. The existing public wallet link remains usable. Other certificate websites are not automatically synchronized.
- **Projects:** In a public repository you own, edit its About section and add the GitHub topic `il-cyber-featured`. At the next successful refresh a card links to that repository. Remove the topic to remove the card. The profile repository remains featured; untagged or private repositories are excluded. Use this topic only for projects you deliberately want to showcase.
- The script refreshes only the BADGES and PROJECTS blocks between the IL-CYBER README markers; do not remove those markers. The rest of the design stays intact. Previously public credentials or projects can remain in Git history; removing a card does not erase historic commits.

### Maintain Microsoft Learn badges

The Microsoft Learn section in `README.md` is a manually maintained snapshot, separate from the automatic Credly and project refresh. Only add modules that have actually been completed.

1. Confirm the completion and module title in the personal Microsoft Learn achievement record.
2. Open the official module or its learning path and inspect its displayed badge image. Copy the exact HTTPS image URL; filenames are not always identical to module titles.
3. In the `MICROSOFT-LEARN` marker block, add an image at width 64 before the matching module title, using the existing two-column table markup. Keep the achievement-record link and assessment status accurate.
4. Update the displayed count and last-reviewed date. Check the rendered GitHub README for every badge image, including both columns, and verify the profile link. If the official image cannot be verified, keep the last verified snapshot unchanged until the correct artwork is found; never use a guessed or unrelated badge. Run the offline regression suite before merging: `python3 -m unittest discover -s tests -v`. The Microsoft Learn test checks the displayed count, unique module titles, one official image per module, and achievement-record links. It does not check remote image availability, so inspect the rendered README as well.

For the introductory cybersecurity modules, the [official learning path](https://learn.microsoft.com/en-us/training/paths/describe-basic-concepts-of-cybersecurity/) displays the matching Microsoft artwork. Do not confuse module badges with professional certifications.

## Validate changes before publishing

From a local checkout of this repository, run:

```bash
python3 -m unittest discover -s tests -v
```

The tests use synthetic fixture data and do not contact GitHub or Credly, so no token or account credentials are needed. They check public badge deduplication, project selection, generated SVG validity, and that invalid feeds do not erase the previously published README.

The **Validate profile synchronization** workflow runs these checks automatically when relevant code, tests, or workflow configuration changes. Open the Actions tab to view the outcome or run the workflow manually. It uses read-only repository permissions and does not publish changes. This is separate from the daily contribution and credential refresh.

If you find a privacy or security concern, follow [SECURITY.md](SECURITY.md). Do not post credentials, non-public project data, or workplace records in an issue.

## Customize

- Credly links to Israel Limma's public badge wallet (https://www.credly.com/users/israel-limma/badges/credly). Microsoft Learn links to the personal [achievement record](https://learn.microsoft.com/en-us/users/israellimma-3540/achievements).
- Update the technology stack and learning modules as real experience grows; identify planned vs. completed work honestly.
- The six module rings start at a manually chosen 5% baseline, not an assessed skill score. Increase the corresponding labeled percentage and arc in `assets/learning-modules.svg` and its embedded copy `assets/command-center.svg` only as the operator reports real progress; update the accessible descriptions and README alt text as well. The ring arc's first dash length is `2 × π × 29 × percentage / 100` SVG units.
- Feature real public projects using the topic described above, without publishing restricted workplace details.
- The graphics are standalone SVGs without JavaScript or external image loads. Animation display depends on the browser or GitHub renderer; the static frames still show the designs.

Preview live at https://github.com/Israel-Limma.
