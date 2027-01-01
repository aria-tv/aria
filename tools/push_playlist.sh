#!/usr/bin/env bash
# Caller stages only its owned files. Retry non-overlapping pushes, but do
# not publish stale output if an upstream change touches watched inputs.
set -euo pipefail
branch="$1"; message="$2"; shift 2
watch=("$@")
case "$branch" in main|master) ;; *) echo "Refusing to push to an unexpected branch."; exit 1;; esac
if [[ ${#watch[@]} -eq 0 ]]; then echo "Missing watched inputs"; exit 1; fi
if git diff --cached --quiet; then
  echo "No playlist changes to publish."
  exit 0
fi
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git commit -m "$message"
remote="refs/remotes/origin/$branch"
for attempt in 1 2 3; do
  if ! git fetch --no-tags origin "refs/heads/$branch:$remote"; then
    echo "Could not refresh remote; attempt $attempt of 3."
    sleep 2
    continue
  fi
  if git merge-base --is-ancestor HEAD "$remote"; then
    echo "Commit already present on remote."
    exit 0
  fi
  base="$(git rev-parse HEAD^)"
  if ! git merge-base --is-ancestor "$base" "$remote"; then
    echo "Upstream history changed; rerun from the current branch."
    exit 1
  fi
  if ! git diff --quiet "$base" "$remote" -- "${watch[@]}"; then
    echo "Upstream playlist inputs or outputs changed. Rerun this workflow; refusing stale output."
    exit 1
  fi
  if ! git -c rebase.autoStash=false rebase "$remote"; then
    git rebase --abort || true
    echo "Rebase conflict; rerun from the current branch."
    exit 1
  fi
  if git push origin "HEAD:refs/heads/$branch"; then
    echo "Playlist changes published."
    exit 0
  fi
  echo "Push failed; retry $attempt of 3."
  sleep 2
done
echo "Push did not succeed after three attempts."
exit 1
