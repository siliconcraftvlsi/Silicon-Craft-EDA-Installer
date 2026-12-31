#!/usr/bin/env bash
# Fast CLI regression tests. No dependency installation or network access.
set -euo pipefail
cd "$(dirname "$0")/.."
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export HOME="$scratch/home"
reject() {
    if "$@" >"$scratch/output" 2>&1; then
        printf 'Expected failure: %s\n' "$*" >&2
        exit 1
    fi
}
for file in *.sh tests/*.sh; do
    bash -n "$file"
    if grep -q $'\r' "$file"; then echo "CRLF: $file" >&2; exit 1; fi
done
bash install.sh --help | grep 'Silicon Craft VLSI'
reject bash install.sh --dry-run --unknown
reject bash install.sh --dry-run --jobs 0
reject bash install.sh --dry-run --jobs -2
reject bash install.sh --dry-run --prefix /
reject bash install.sh --dry-run --cache
reject bash install.sh --dry-run --verify --deps-only
reject bash install.sh --dry-run --deps-only --no-apt
reject bash install.sh --verify --prefix "$scratch/missing"
[[ ! -e "$scratch/missing" ]]
plan=$(bash install.sh --all --dry-run)
for dep in flex bison tcl-dev tk-dev zstd git ngspice gtkwave python3-venv podman gcc-riscv64-unknown-elf; do
    grep -qw -- "$dep" <<<"$plan"
done
for group in native all sky130 asap7 openlane analog physical digital timing riscv; do
    bash install.sh "--$group" --prefix "$scratch/tools" --dry-run >"$scratch/plan"
    grep -Fq 'Dry run complete' "$scratch/plan"
done
bash install.sh --digital --dry-run >"$scratch/plan"
! grep -qwE 'podman|ngspice|zstd|swig' "$scratch/plan" || exit 1
bash install.sh --analog --dry-run >"$scratch/plan"
grep -qw 'ngspice' "$scratch/plan"
grep -qw 'sky130' "$scratch/plan"
bash install.sh --physical --dry-run >"$scratch/plan"
for group in digital orfs sky130 asap7; do
    grep -qw "$group" "$scratch/plan"
done
bash install.sh --native --dry-run >"$scratch/plan"
if grep -qw 'podman' "$scratch/plan"; then
    echo 'Native installation unexpectedly requires Podman' >&2
    exit 1
fi
[[ ! -e "$HOME" && ! -e "$scratch/tools" ]]
echo 'PASS: CLI, script syntax, profiles and read-only dry runs'
