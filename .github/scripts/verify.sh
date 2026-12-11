#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
profile=${1:-pages}
case "$profile" in
    pages) command='python -B .github/scripts/check-pages.py' ;;
    *) printf 'Usage: bash .github/scripts/verify.sh [pages] [expected-sha]
' >&2; exit 2 ;;
esac

head_sha=$(git rev-parse HEAD)
expected_sha=${2:-}
initial_status=$(git --no-optional-locks status --porcelain --untracked-files=normal)
if [[ -n "$expected_sha" && ( "$expected_sha" != "$head_sha" || -n "$initial_status" ) ]]; then
    printf 'Expected a clean checkout at %s (HEAD %s).
' "$expected_sha" "$head_sha" >&2
    exit 2
fi

result=0
bash -c "$command" || result=$?
if [[ "$head_sha" != "$(git rev-parse HEAD)" || "$initial_status" != "$(git --no-optional-locks status --porcelain --untracked-files=normal)" ]]; then
    printf 'The checkout changed during verification. Run the check again.
' >&2
    result=2
fi

report() {
    printf '### Verification

- SHA: `%s`
- Command: `%s`
- Exit code: %s
' "$head_sha" "$command" "$result"
    if [[ -n "$initial_status" ]]; then
        printf '%s
' '- Checkout contains uncommitted changes.'
    fi
}

report
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
    report >> "$GITHUB_STEP_SUMMARY"
fi
exit "$result"
