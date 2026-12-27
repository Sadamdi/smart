#!/bin/bash
# Pemeriksaan sebelum push: atribusi AI, kata terlarang, rahasia, dan nama internal pada commit yang belum ada di basis.
#   bash agents/tools/cek-commit.sh [basis]     bawaan origin/testing
# Nama internal tambahan (klien, server, proyek lain) dibaca dari agents/nama-internal.txt, satu pola per baris.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."; B="${1:-origin/testing}"; gagal=0
lapor() { if [ -n "$2" ]; then echo "GAGAL $1"; echo "$2" | cut -c1-200 | head -8; gagal=1; else echo "OK    $1"; fi; }
PESAN="$(git log "$B..HEAD" --format='%an %ae %cn %ce%n%B')"
TAMBAH="$(git diff "$B...HEAD" -- . ':!*.lock' ':!*package-lock.json' ':!*.svg' ':!*.figcraft' ':!agents/tools/cek-commit.sh' | grep -E '^\+' | grep -vE '^\+\+\+')"
lapor "tanpa atribusi AI" "$(printf '%s\n%s' "$PESAN" "$TAMBAH" | grep -iE 'co-authored-by|noreply@anthropic|cursoragent@|generated with .*(claude|cursor|copilot|codex|gemini)')"
lapor "tanpa istilah terlarang" "$(printf '%s\n%s' "$PESAN" "$TAMBAH" | grep -iE 'simple additive|pencocokan|ms project')"
lapor "tanpa rahasia" "$(printf '%s' "$TAMBAH" | grep -E '(BEGIN [A-Z ]*PRIVATE KEY|sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|gh[pous]_[A-Za-z0-9]{30,}|://[^/ :@]+:[^/ @]+@)' | sed -E 's/[A-Za-z0-9_-]{16,}/<disembunyikan>/g')"
[ -f agents/nama-internal.txt ] && lapor "tanpa nama internal" "$(printf '%s\n%s\n%s' "$PESAN" "$TAMBAH" "$(git branch --show-current)" | sed -E 's/(127\.0\.0\.1|0\.0\.0\.0|localhost):[0-9]+/lokal/g' | grep -iEf <(grep -v '^#' agents/nama-internal.txt | tr -d '\r' | sed '/^$/d'))"
echo "commit diperiksa: $(git rev-list --count "$B..HEAD")"; exit $gagal
