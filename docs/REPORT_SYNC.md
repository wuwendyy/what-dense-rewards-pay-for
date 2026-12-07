# Writing the report: the repo and Overleaf

**The source of truth is `report/` in this repo.** The Overleaf project
(<https://www.overleaf.com/project/6b147519008295e59982e389>) mirrors only `report/`, through `git subtree`, for live preview, comments and quick edits. The rest of the repo never goes to Overleaf.

```
report/
  hanyu/vN/           Hanyu's versions; vN+1 starts as a copy of vN, older versions stay as they are
  wendy/<version>/    Wendy's versions (her working copy is still main.tex, sections/, figures/, custom.bib at the top)
  final/              the final report, assembled later
  acl.sty, acl_natbib.bst
```

Each version folder is self-contained, in the same shape:

```
  main.tex            ACL preamble; \input{} of each section; "preprint" mode (named, page numbers)
  sections/NN_*.tex   one file per section of the course spec (docs/REPORT_SPEC.md), numbered in reading order
  figures/            figures and the scripts that draw them
  custom.bib          references
  acl.sty, acl_natbib.bst
```

A version compiles from its own folder (`latexmk -pdf main.tex`) and on Overleaf with Menu → Main document =
`<folder>/main.tex`: the macro `\vdir`, set by `\IfFileExists{<folder>/main.tex}`, prefixes every path, so the same file
works from the folder and from the project root. Never edit another person's version.

## Who does what

- **Hanyu and Wendy can both sync** (`shared/sync_overleaf.sh`), each from their own clone with their own Overleaf
  token. Hanyu links the project once (`setup`); anyone else attaches with `join`.
- **Always `git pull --no-rebase origin main` right before syncing and `git push origin main` right after.** If you skip it,
  nothing breaks: an Overleaf edit can reach a clone both through Overleaf and through GitHub, and git merges the two
  copies into one (tested). Pulling first just keeps that window short and avoids an extra merge commit.
- **Everyone, including Claude sessions:** edit `report/` in the repo, commit with a `[report]` prefix, and push to
  GitHub as usual. People can also edit directly on Overleaf; those edits come back at the next sync.
- **Claude sessions do not run the sync script or touch the `overleaf` remote** unless asked to (it needs your token,
  and an autonomous session syncing on its own would surprise the other person).
- **Section owners:** Wendy: Introduction, Related Work, Method, the preregistered and sealed results (Stage 2,
  wave 2). Hanyu: Data, the mechanism results (controls, anti-loop split, placebo), Discussion, Limitations. Shared:
  Abstract, Conclusion, Ethics, Contributions.
- **Schedule:** final deadline 12/7 23:59; a submittable version by the end of 12/6; results that land after that
  (the 150-step runs, about 12/7 morning) are added on 12/7.

## One-time setup (Hanyu, once for the project)

1. **Overleaf git token:** Account Settings → Git Integration → Generate token. Git logs in with username `git` and
   the token as the password, and the macOS keychain stores it after first use. To be asked only for the token:
   `git config --global credential.https://git.overleaf.com.username git`.
2. **The project:** the existing one works even though it was created from the ACL template. Setup replaces the
   template's files with an ordinary commit, so no force push is needed; Overleaf refuses force pushes, and every new
   project starts with a commit. Share it with Wendy as an editor.
3. **Link it**, from the repo root (run it yourself so the token prompt reaches you; in Claude Code, prefix with `!`):
   ```
   shared/sync_overleaf.sh setup https://git.overleaf.com/6b147519008295e59982e389
   ```
   It (1) replaces the Overleaf project's files with `report/` and pushes, (2) links `report/` with
   `git subtree add --squash`, which becomes `report/`'s first commit in the repo, and (3) checks that the linked
   `report/` matches what was there before. It refuses to run twice.
4. `git push origin main`
5. In Overleaf: Menu → Main document = the version to view (for example `hanyu/v1/main.tex`), Compiler = pdfLaTeX.

**Wendy (or any other clone), once:** generate your own Overleaf git token as in step 1, then from the repo root,
after `git pull origin main`:
```
shared/sync_overleaf.sh join https://git.overleaf.com/6b147519008295e59982e389
```
It only adds the `overleaf` remote, and refuses unless this clone already has the linked `report/` from GitHub.

**If git cannot prompt for the token** (Claude Code's `!` shell, or a VS Code terminal whose password helper is not
reachable, which fails with "Missing or invalid credentials"): store the token once from a real terminal, after which
nothing prompts again:
```
git config --global credential.https://git.overleaf.com.username git
GIT_ASKPASS= git ls-remote https://git.overleaf.com/6b147519008295e59982e389    # paste the token when asked
```

## Everyday use (either of you)

```
git pull --no-rebase origin main # first: teammates' commits from GitHub (a merge, never a rebase: see rule 1)
shared/sync_overleaf.sh pull     # Overleaf edits -> repo (one "[report] sync from Overleaf" commit)
shared/sync_overleaf.sh          # pull first, then repo edits -> Overleaf
git push origin main             # last: the script never pushes to GitHub itself
```

Sync when you open Overleaf, when you leave it, and after pulling teammates' commits from GitHub.

**Conflicts:** if the same lines changed on both sides, the script stops and lists the files. Fix the conflict
markers, then `git add <files> && git commit --no-edit`, and run it again. A push is refused while Overleaf has edits
you have not pulled; the script always pulls first, so just rerun it.

## Rules

1. **Never rebase over a sync.** Each sync makes merge commits that tie `report/` to Overleaf; a rebase (`git pull
   --rebase`, `git rebase`, or `pull.rebase=true` in your git config) flattens them and breaks the link. Pull with
   `--no-rebase`. If a rebase stops on a commit named "Squashed 'report/' …", run `git rebase --abort`.
2. Never rename or move `report/`; the link is tied to that path.
3. Commit `report/` edits before syncing (the script refuses otherwise).
4. Avoid editing the same section on Overleaf and in the repo between two syncs; one file per section makes this easy.
5. Put the source of every number in a `%` comment next to it (the result file it comes from), so the numbers can be
   audited against `results/`.
6. Do not commit build output (`report/.gitignore` covers it) or the Overleaf token.

**Local build:** `cd report/<version folder> && latexmk -pdf main.tex` (build files are ignored). Overleaf builds on its
own.

**Overleaf's git limits:** one branch (`main`), no force push, no symlinks, no submodules or LFS, and limits on file
size and count. Git access is a premium feature, which the CMU affiliation provides.

The workflow and the script were tested end to end against local stand-ins for Overleaf (an initial commit, force
pushes refused) and GitHub: first push, edits both ways, edits to different files on both sides, a refused push
before pull, a same-line conflict, and two people syncing from two clones, including one syncing without pulling
GitHub first (the edit that arrived by both routes merged into a single copy; Overleaf and both clones ended
identical).
