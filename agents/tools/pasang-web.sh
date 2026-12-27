#!/bin/bash
# Memasang web dari satu commit ke hosting (penggabungan ke main TIDAK memasang web sendiri).
#   bash agents/tools/pasang-web.sh smart|doktoral [commit]          hanya menyiapkan dan menampilkan rencana
#   bash agents/tools/pasang-web.sh smart|doktoral origin/main --ya  memasang ke produksi (butuh izin pemilik proyek)
# Satu kode untuk dua situs; bedanya NEXT_PUBLIC_EDISI yang tersimpan di proyek hosting masing-masing. Nilainya dari agents/lokal.env.
set -euo pipefail
case "${1:-}" in smart | doktoral) ;; *) echo "pakai: smart | doktoral"; exit 2 ;; esac
REF="${2:-origin/main}"; cd "$(dirname "${BASH_SOURCE[0]}")/../.."; [ -f agents/lokal.env ] && . agents/lokal.env
[ "$1" = smart ] && ID="${WEB_SMART:-}" || ID="${WEB_DOKTORAL:-}"
: "${ID:?isi agents/lokal.env dari agents/tools/lokal.env.example}" "${WEB_ORG:?}" "${WEB_PASANG:?}" "${WEB_FOLDER:?}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
git archive "$REF:apps/web" | tar x -C "$T"
rm -f "$T"/.env.local; mkdir -p "$T/$WEB_FOLDER"
printf '{"projectId":"%s","orgId":"%s"}' "$ID" "$WEB_ORG" > "$T/$WEB_FOLDER/project.json"
echo "$1 dari $(git log -1 --format='%h %s' "$REF"), $(find "$T" -type f | wc -l) berkas"
[ "${3:-}" = "--ya" ] || { echo "Baru rencana. Tambahkan --ya untuk memasang."; exit 0; }
cd "$T" && $WEB_PASANG
