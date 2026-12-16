#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C

root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
cd "$root" || exit 1
if [[ ! -f .blocklist ]]; then
  echo ".blocklistがありません。氏名や会社名などを、1行ずつ書いてください" >&2
  exit 1
fi
[[ -r .blocklist ]] || exit 1

failed=0
words=()
while IFS= read -r word || [[ -n "$word" ]]; do
  word=${word%$'\r'}
  [[ "$word" =~ ^[[:space:]]*$ ]] || words+=(-e "$word")
done < .blocklist

patterns=(
  -e '(AKIA|ASIA)[A-Z0-9]{16}'
  -e "(aws_secret_access_key|secret_key|api_key|token|password)[\"']?[[:space:]]*[:=][[:space:]]*[\"']?[!#-&(-~]{16,}"
  -e '-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----'
  -e '[[:alnum:]_.%+-]+@[[:alnum:].-]+\.[[:alpha:]]{2,}'
)

has_account() {
  local rest="$1" digits
  while [[ $rest =~ [0-9]+ ]]; do
    digits=${BASH_REMATCH[0]}
    rest=${rest#*"$digits"}
    [[ ${#digits} == 12 ]] || continue
    case "$digits" in
      123456789012|000000000000) continue ;;
      *) return 0 ;;
    esac
  done
  return 1
}

scan() {
  local label="$1" file line value found=1
  shift
  git grep --no-color --no-textconv -a -n -z "$@" -- 2>/dev/null |
    (
      while IFS= read -r -d '' file &&
            IFS= read -r -d '' line &&
            IFS= read -r value; do
        if [[ "$label" == "[警告]" ]]; then
          has_account "$value" || continue
        fi
        [[ "$label" != "[履歴]" ]] || file=${file#*:}
        printf '%s %q:%s\n' "$label" "$file" "$line"
        found=0
      done
      exit "$found"
    )
  local status=("${PIPESTATUS[@]}")
  (( status[0] <= 1 && status[1] <= 1 )) || exit 1
  if (( status[1] == 0 )); then failed=1; fi
}

check_files() {
  scan "[検出]" "$@" -Ei "${patterns[@]}"
  scan "[警告]" "$@" -E -e '[0-9]{12}'
  if (( ${#words[@]} )); then
    scan "[禁止語]" "$@" -Fi "${words[@]}"
  fi
}

check_files
check_files --cached

if (( ${#words[@]} )); then
  commits=$(git rev-list --all HEAD 2>/dev/null) || commits=$(git rev-list --all) || exit 1
  for commit in $commits; do
    scan "[履歴]" -Fi "${words[@]}" "$commit"
  done
  git log --all --format='%an%n%ae%n%cn%n%ce%n%B' |
    grep -ainF "${words[@]}" |
    cut -d: -f1 |
    while IFS= read -r line; do
      printf '[履歴] COMMIT_LOG:%s\n' "$line"
    done
  status=("${PIPESTATUS[@]}")
  (( status[0] == 0 && status[1] <= 1 && status[2] == 0 && status[3] == 0 )) || exit 1
  if (( status[1] == 0 )); then failed=1; fi
fi

(( failed == 0 )) || exit 1
echo "OK"
