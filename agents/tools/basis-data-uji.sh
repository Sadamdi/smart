#!/bin/bash
# Basis data uji di laptop (PostgreSQL 16, port 55432), terpisah dari produksi.
#   bash agents/tools/basis-data-uji.sh mulai      nyalakan; bila belum ada, dibuat beserta semua tabel
#   bash agents/tools/basis-data-uji.sh henti
#   . agents/tools/env-uji.sh                      WAJIB sebelum menjalankan backend, skrip, atau tes yang butuh basis data
# Kolom vektor dibuat sebagai TEXT karena pgvector tidak terpasang di laptop: pencarian kemiripan tidak bisa diuji di sini.
SINI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; AKAR="$(cd "$SINI/../.." && pwd)"
BIN="${PG_BIN:-/c/Program Files/PostgreSQL/16/bin}"; DATA="${PG_UJI:-$(dirname "$AKAR")/.pg-uji}"
case "$1" in
  mulai)
    [ -d "$DATA" ] || "$BIN/initdb.exe" -D "$DATA" -U uji -A trust -E UTF8 --locale=C > /dev/null || exit 1
    "$BIN/pg_ctl.exe" -D "$DATA" status > /dev/null 2>&1 || "$BIN/pg_ctl.exe" -D "$DATA" -o "-p 55432 -c listen_addresses=127.0.0.1" -l "$DATA/server.log" -w start > /dev/null 2>&1 < /dev/null || { tail -5 "$DATA/server.log"; exit 1; }
    "$BIN/psql.exe" -h 127.0.0.1 -p 55432 -U uji -d postgres -tAc "select 1 from pg_database where datname='smart'" | grep -q 1 || "$BIN/createdb.exe" -h 127.0.0.1 -p 55432 -U uji smart || exit 1
    . "$SINI/env-uji.sh"; cd "$AKAR/apps/backend" && PYTHONPATH=. uv run python "$(cygpath -w "$SINI/buat_tabel_uji.py")" ;;
  henti) "$BIN/pg_ctl.exe" -D "$DATA" -m fast stop ;;
  *) echo "pakai: mulai | henti"; exit 2 ;;
esac
