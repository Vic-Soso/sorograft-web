#!/usr/bin/env bash
# Compares the sorograft commit pinned in engine/Cargo.toml with
# sorograft's main branch. Prints a Markdown issue body listing the newer
# commits and exits 0 when main has moved; exits 3 when the pin is current.
# Needs GH_TOKEN for the GitHub API (read-only on sorograft).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

pinned=$(grep -oE 'sorograft-labs/sorograft", rev = "[0-9a-f]{40}"' engine/Cargo.toml | grep -oE '[0-9a-f]{40}')
[ -n "$pinned" ] || { echo "no sorograft rev found in engine/Cargo.toml" >&2; exit 1; }

compare=$(gh api "repos/sorograft-labs/sorograft/compare/${pinned}...main")
ahead=$(jq -r '.ahead_by' <<< "$compare")
if [ "$ahead" = "0" ]; then
  echo "engine/Cargo.toml pins sorograft main (${pinned:0:7})." >&2
  exit 3
fi
head=$(jq -r '.commits[-1].sha' <<< "$compare")

cat <<BODY
sorograft's \`main\` is **${ahead} commit(s)** ahead of the rev pinned in \`engine/Cargo.toml\` (\`${pinned:0:7}\`).

| Commit | Summary |
|---|---|
BODY
# First line of each message, oldest first; pipes escaped for the table.
jq -r '.commits[] | "| [`\(.sha[0:7])`](\(.html_url)) | \(.commit.message | split("\n")[0] | gsub("\\|"; "\\\\|")) |"' <<< "$compare"
cat <<BODY

To update, set \`rev = "${head}"\` in \`engine/Cargo.toml\`, run \`cargo update --manifest-path engine/Cargo.toml -p sorograft\`, and check sorograft's CHANGELOG for changes to the JSON report or new rule ids the UI should know about.

[Full comparison](https://github.com/sorograft-labs/sorograft/compare/${pinned}...main)
BODY
