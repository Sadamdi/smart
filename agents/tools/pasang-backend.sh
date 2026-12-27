#!/bin/bash
# Memasang berkas backend yang berubah ke server produksi lalu memulai ulang layanannya.
#   bash agents/tools/pasang-backend.sh <commit_terpasang> <commit_baru>        hanya menampilkan rencana
#   bash agents/tools/pasang-backend.sh <commit_terpasang> <commit_baru> --ya   memasang (butuh izin pemilik proyek)
# commit_terpasang = origin/main SEBELUM penggabungan. Catat dulu: git rev-parse origin/main
# Hanya menyalin app/ dan scripts/. Berhenti bila ada migrasi, dependensi, atau berkas terhapus: kerjakan itu manual lebih dulu
# (agents/RILIS.md), lalu ulangi dengan LANJUT=1.
set -euo pipefail
LAMA="${1:?commit yang terpasang}"; BARU="${2:?commit baru}"; YA="${3:-}"
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
AWAL=apps/backend; [ -f agents/lokal.env ] && . agents/lokal.env
KHUSUS="$(git diff --name-only "$LAMA" "$BARU" -- $AWAL/alembic $AWAL/migrations $AWAL/pyproject.toml $AWAL/uv.lock; git diff --name-only --diff-filter=DR "$LAMA" "$BARU" -- $AWAL/app $AWAL/scripts)"
mapfile -t F < <(git diff --name-only --diff-filter=AMR "$LAMA" "$BARU" -- $AWAL/app $AWAL/scripts | sed "s#^$AWAL/##")
[ -n "$KHUSUS" ] && { echo "PERLU LANGKAH MANUAL (migrasi, dependensi, atau berkas terhapus):"; echo "$KHUSUS"; }
[ ${#F[@]} -eq 0 ] && { echo "Tidak ada berkas backend yang berubah."; exit 0; }
printf '%s berkas akan disalin:\n' ${#F[@]}; printf '  %s\n' "${F[@]}"
[ "$YA" = "--ya" ] || { echo "Baru rencana. Tambahkan --ya untuk memasang."; exit 0; }
[ -n "$KHUSUS" ] && [ "${LANJUT:-}" != 1 ] && { echo "Berhenti. Selesaikan langkah manual dulu, lalu LANJUT=1."; exit 1; }
: "${SERVER_SMART:?isi agents/lokal.env dari agents/tools/lokal.env.example}" "${SERVER_FOLDER:?}" "${SERVER_LAYANAN:?}" "${SERVER_PEMILIK:?}" "${SERVER_HEALTH:?}"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
git archive "$BARU:$AWAL" "${F[@]}" | tar x -C "$T"
find "$T" -name "*.py" -exec sed -i 's/\r$//' {} +   # git archive di Windows menghasilkan CRLF
tar cz -C "$T" . | timeout 100 ssh -o ConnectTimeout=12 "$SERVER_SMART" "cd '$SERVER_FOLDER' && tar xz && chown -R $SERVER_PEMILIK:$SERVER_PEMILIK app scripts && { systemctl kill -s TERM $SERVER_LAYANAN || true; sleep 3; systemctl restart --no-block $SERVER_LAYANAN; for i in \$(seq 1 25); do sleep 1; c=\$(curl -s -m 3 -o /dev/null -w '%{http_code}' $SERVER_HEALTH || true); [ \"\$c\" = 200 ] && break; done; echo \"health \$c setelah \$i detik\"; [ \"\$c\" = 200 ]; }"
