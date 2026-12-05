#!/usr/bin/env bash
# Sync report/ with its Overleaf project (git subtree). See docs/REPORT_SYNC.md. Run from anywhere in the repo.
#
#   shared/sync_overleaf.sh setup <overleaf-git-url>   one time, by whoever links it first: put report/ on Overleaf, link it
#   shared/sync_overleaf.sh join  <overleaf-git-url>   once per extra clone, after setup: add the overleaf remote
#   shared/sync_overleaf.sh pull                       Overleaf edits -> repo (a squashed merge commit)
#   shared/sync_overleaf.sh push                       pull first, then repo edits -> Overleaf
#   shared/sync_overleaf.sh                            same as push (pull, then push)
#
# It never force-pushes (Overleaf refuses that anyway) and never pushes to GitHub: run `git push origin main` after.
# Overleaf login: username "git", password = your Overleaf git token (Account Settings -> Git Integration).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
P=report REMOTE=overleaf
die() { echo "sync_overleaf: $*" >&2; exit 1; }
branch() {   # Overleaf's only branch: "main" for new projects, "master" for old ones
  local b; b=$(git ls-remote --symref "$1" HEAD 2>/dev/null | awk '/^ref:/ {sub("refs/heads/", "", $2); print $2}')
  echo "${b:-main}"
}
clean_or_die() {
  [ -z "$(git status --porcelain -- "$P")" ] || die "uncommitted changes in $P/: commit them first (git add $P && git commit)"
  ! git rev-parse -q --verify MERGE_HEAD >/dev/null || die "a merge is in progress: finish it (resolve, git add, git commit) first"
}
pull() {
  clean_or_die
  local br; br=$(branch "$REMOTE")
  if ! git subtree pull -q --prefix="$P" "$REMOTE" "$br" --squash -m "[report] sync from Overleaf"; then
    echo "sync_overleaf: CONFLICT. Files to resolve:" >&2; git diff --name-only --diff-filter=U >&2
    die "edit them, then: git add <files> && git commit --no-edit, and run this script again"
  fi
  echo "pulled Overleaf ($br) into $P/"
}
push() {
  pull
  git subtree push -q --prefix="$P" "$REMOTE" "$(branch "$REMOTE")" >/dev/null 2>&1 \
    || die "push to Overleaf failed (someone edited Overleaf in the last few seconds? run it again)"
  echo "pushed $P/ to Overleaf. Now: git push origin main"
}
setup() {
  local url=${1:-}; [ -n "$url" ] || die "usage: $0 setup https://git.overleaf.com/<project-id>"
  git remote get-url "$REMOTE" >/dev/null 2>&1 && die "remote '$REMOTE' already exists: setup was already done"
  [ -d "$P" ] || die "no $P/ folder"
  [ -z "$(git ls-files -- "$P")" ] || die "$P/ is already committed; setup expects it untracked (see docs/REPORT_SYNC.md)"
  local tmp; tmp=$(mktemp -d); trap "rm -rf '$tmp'" EXIT   # expanded now: tmp is local
  git ls-files --others --exclude-standard -- "$P" | sed "s|^$P/||" > "$tmp/files"
  echo "1/3 replacing the Overleaf project's files with $P/ ($(wc -l < "$tmp/files" | tr -d ' ') files)"
  git clone -q "$url" "$tmp/ov"
  (cd "$tmp/ov" && git rm -rq --ignore-unmatch . && rsync -a --files-from="$tmp/files" "$OLDPWD/$P/" ./ \
     && git add -A && git commit -qm "Replace the template with the FluxPO report (report/ in the repo)" && git push -q origin HEAD)
  echo "2/3 linking $P/ to Overleaf (git subtree add --squash)"
  git remote add "$REMOTE" "$url"
  mv "$P" "$tmp/aside"
  if ! git subtree add -q --prefix="$P" "$REMOTE" "$(branch "$REMOTE")" --squash -m "[report] link report/ to Overleaf (git subtree)"; then
    mv "$tmp/aside" "$P"; git remote remove "$REMOTE"; die "subtree add failed; report/ restored, remote removed"
  fi
  echo "3/3 checking the linked $P/ matches what was there before"
  if diff -rq -x .DS_Store "$P" "$tmp/aside" | grep -v "^Only in $tmp/aside: figures$"; then
    cp -R "$tmp/aside" "$P.before-link"; die "differences above; the old copy is kept in $P.before-link"
  fi
  echo "done. Next: git push origin main; in Overleaf set Menu -> Main document = main.tex"
}
join() {
  local url=${1:-}; [ -n "$url" ] || die "usage: $0 join https://git.overleaf.com/<project-id>"
  git remote get-url "$REMOTE" >/dev/null 2>&1 && die "remote '$REMOTE' already exists"
  [ -n "$(git log -1 --grep="git-subtree-dir: $P" --format=%h)" ] \
    || die "$P/ is not linked to Overleaf in this clone's history yet: git pull origin main first (or run setup)"
  git remote add "$REMOTE" "$url" && git fetch -q "$REMOTE" && echo "joined: this clone can now run pull/push"
}
case "${1:-push}" in
  setup) setup "${2:-}" ;;
  join)  join "${2:-}" ;;
  pull)  pull ;;
  push)  push ;;
  *)     die "unknown command: $1 (setup <url> | join <url> | pull | push)" ;;
esac
