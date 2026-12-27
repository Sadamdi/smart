# Dimuat dengan titik: . agents/tools/env-uji.sh
# apps/backend/.env di laptop menunjuk basis data PRODUKSI. Nilai di bawah menimpanya. Semuanya nilai uji, bukan rahasia.
export DATABASE_URL="postgresql+psycopg://uji@127.0.0.1:55432/smart" APP_ENV=dev PENJADWAL_AKTIF=false
export KUNCI_ENKRIPSI="" JWT_SECRET="$(head -c 32 /dev/urandom | base64)" JWT_ACCESS_MENIT=600 CORS_ORIGINS="http://localhost:3000"
