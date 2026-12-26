#!/usr/bin/env bash
# Deletes the Neon copies of preview databases that no open pull request uses.
# Neon's free plan holds few copies, and Vercel keeps old previews for weeks, so
# without this new previews fail with "Resource provisioning failed".
# Run by .github/workflows/preview-databases.yml.
set -euo pipefail

: "${NEON_API_KEY:?Add the NEON_API_KEY secret (see docs/DEPLOYMENT.md)}"
: "${NEON_PROJECT_ID:?}" "${GITHUB_REPOSITORY:?}"

api="https://console.neon.tech/api/v2/projects/$NEON_PROJECT_ID/branches"
neon() {
  curl --fail --silent --show-error --retry 3 --max-time 30 \
    -H "Authorization: Bearer $NEON_API_KEY" -H "Accept: application/json" "$@"
}

# Assigned first, so a failed request stops the script instead of looking like
# "no open pull requests" and deleting copies still in use.
open=$(gh api --paginate "repos/$GITHUB_REPOSITORY/pulls?state=open&per_page=100" --jq '.[].head.ref')
branches=$(neon "$api?limit=100")

# Only "preview/<git branch>" copies qualify: never the default (production)
# or a protected branch. Copies under an hour old are kept, because their pull
# request may not be open yet, unless theirs was just closed.
stale=$(jq -r --arg open "$open" --arg closed "${CLOSED_BRANCH:-}" '
  ($open | split("\n")) as $used
  | .branches[]
  | select(.name | startswith("preview/"))
  | select((.default or .primary or .protected) | not)
  | (.name | ltrimstr("preview/")) as $git
  | select($used | index([$git]) | not)
  | select($git == $closed or (.created_at | sub("\\.[0-9]+"; "") | fromdate) < now - 3600)
  | "\(.id) \(.name)"' <<<"$branches")

if [ -z "$stale" ]; then
  echo "Nothing to delete."
  exit 0
fi

while read -r id name; do
  neon -X DELETE "$api/$id" >/dev/null
  echo "Deleted $name"
done <<<"$stale"
