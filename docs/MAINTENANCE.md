[MAINTENANCE.md](https://github.com/user-attachments/files/37091667/MAINTENANCE.md)
# Maintainer checklist

## Issue triage

Review open [issues](https://github.com/aria-tv/aria/issues) individually. Create these labels if needed:

| Label | Use |
|---|---|
| `permission-review` | Permission and prioritize review |
| `broken-listing` | Unavailable or incorrect entry |
| `website` | Layout, accessibility, search, or navigation |
| `automation` | GitHub Actions or scheduled jobs |
| `documentation` | README, guides, or policy improvements |
| `needs-info` | More non-sensitive information required |
| `duplicate` | Same issue already reported |
| `resolved` | Fix verified with suitable evidence |

Do not close reports simply because they are old. Identify duplicates, link the original report, and explain closures. Keep unresolved permission or security reports prioritized; do not ask reporters to publish private details.

## Workflow maintenance

Automated steps should be reviewed from the Actions tab. A successful job does not establish permission or guarantee playback. Use test fixtures that do not contact media endpoints when testing parsing and validation.

Keep the active workflow filenames, stream directory paths and secrets intact unless a migration is planned and tested. Before removing files, compare them with the active versions and search for path references. Do not remove a deployment workflow merely because more than one appears in Actions: first verify the configured GitHub Pages source under repository settings.

## Documentation

Update the changelog when a meaningful public-facing change is published. Do not manually alter the generated statistics block in README.md.
