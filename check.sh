#!/usr/bin/env bash
set -euo pipefail
report=report.md
printf '# Результаты проверок\n\nКоммит %s\n\n' "$(git rev-parse --short HEAD 2>/dev/null || echo local)" > "$report"
check() {
    printf '## %s\n\n~~~text\n' "$*" | tee -a "$report"
    if "$@" 2>&1 | tee -a "$report"; then
        status=0
    else
        status=$?
    fi
    printf '~~~\n\nКод возврата %s\n\n' "$status" | tee -a "$report"
    return "$status"
}
check black --check --diff src tests
check flake8 src --extend-ignore=CCR001
check flake8 src --max-cognitive-complexity=7 --select=CCR001
check pyrefly check
check vulture src vulture_whitelist.py
check vulture tests vulture_tests.py
check bandit -r src
check bandit -r tests -b evidence/bandit-tests.json
check pytest -q
