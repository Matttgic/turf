#!/usr/bin/env bash
# Branche `donnees` montée dans ./donnees (worktree) pour les workflows.
#   scripts/donnees.sh preparer
#   scripts/donnees.sh publier "message de commit"
set -euo pipefail
DIR=${TURF_DATA_DIR:-donnees}
BR=${TURF_DATA_BRANCH:-donnees}

case "${1:-}" in
  preparer)
    git config --global user.name "turf-bot"
    git config --global user.email "turf-bot@users.noreply.github.com"
    if git ls-remote --exit-code --heads origin "$BR" >/dev/null 2>&1; then
      git fetch --no-tags --depth=1 origin "+refs/heads/$BR:refs/remotes/origin/$BR"
      git worktree add -B "$BR" "$DIR" "origin/$BR"
    else
      git worktree add --detach "$DIR"
      git -C "$DIR" switch --orphan "$BR"
      printf '# Données turf\n\nCollecte PMU publiée par les workflows (ne pas éditer à la main).\n' > "$DIR/README.md"
    fi
    # Ancien projet Vercel encore relié au dépôt : aucun déploiement des données.
    [ -f "$DIR/vercel.json" ] || printf '{\n  "git": { "deploymentEnabled": false }\n}\n' > "$DIR/vercel.json"
    ;;
  publier)
    msg=${2:-"Mise à jour des données"}
    cd "$DIR"
    git add -A
    if git diff --cached --quiet; then
      echo "Rien à publier."
      exit 0
    fi
    git commit -q -m "$msg"
    for i in 1 2 3 4 5; do
      if git push -q origin "HEAD:refs/heads/$BR"; then
        echo "Publié sur $BR."
        exit 0
      fi
      echo "Push refusé, nouvelle tentative ($i)..."
      sleep $((i * 10))
      git fetch --no-tags --depth=50 origin "+refs/heads/$BR:refs/remotes/origin/$BR"
      git rebase "origin/$BR"
    done
    exit 1
    ;;
  *)
    echo "usage: $0 preparer | publier \"message\"" >&2
    exit 2
    ;;
esac
