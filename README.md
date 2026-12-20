# start-check

`/check` for Claude Code: one pass/fail list for a project before you release or submit it.
It also works on its own in a terminal, as `start-check`. It only looks; it never changes the project.

```
my-app · develop 96fe805 · Mon 21 Dec 00:29 · 6 s

✗ Test count  website says 301, but 303 pass
! Saved work  1 changed file not committed (app.js)
✓ Tests       303 pass (2 s)
✓ Branches    main has the same app as develop; only 16 doc or test files differ
✓ Production  deployed Mon 21 Dec 00:27, after main's last app change

1 problem to fix, 1 to look at.
```

| Check | What it looks at |
| --- | --- |
| Tests | `npm test`, pytest or unittest, and the names of the ones that fail |
| Test count | the number your README and website give, against the number that passed |
| Lint | `forge lint` for Atlassian Forge apps, otherwise `npm run lint` |
| npm audit | fails when there are more known problems than last time |
| Saved work | files not committed, commits not pushed, on every branch |
| Branches | whether `main` has the same app as `develop` |
| Production | Forge apps: whether production has main's last app change |
| Secrets | keys and `.env` files in the committed files (it prints file names only) |
| README | links to missing files, and leftovers like "coming soon" |
| Links | every link in the README, and on the project's GitHub Pages site |

The checks run side by side, so it takes about as long as the slowest one. Checks that don't fit
a project are skipped and listed.

## Install

```bash
git clone https://github.com/kendramoss/start-check ~/code/start-check
~/code/start-check/install.sh
```

Needs git, Python 3.11 or newer, and whatever your project's own checks use. Linux or macOS.

## Use

```bash
/check                        # in Claude Code: this project, or the one picked in /issues
/check my-app                 # ~/code/my-app
start-check --accept-audit    # today's npm audit number is fine, compare with it from now on
```

It exits with 1 if something failed, so scripts can use it. Test it with `python3 -m unittest discover -s tests`.
