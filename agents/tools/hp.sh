#!/bin/bash
# HP dan emulator Android lewat adb.
#   bash agents/tools/hp.sh daftar                    perangkat yang tersambung dan emulator yang ada
#   bash agents/tools/hp.sh nyalakan NAMA             emulator tanpa jendela, menunggu sampai siap
#   bash agents/tools/hp.sh pasang berkas.apk         memasang; menolak bila arsitekturnya tidak cocok
#   bash agents/tools/hp.sh buka PAKET                menjalankan aplikasi
#   bash agents/tools/hp.sh foto keluar.png           gambar layar
#   bash agents/tools/hp.sh rekam keluar.mp4 [detik]  rekaman layar, paling lama 170 detik
#   bash agents/tools/hp.sh galat [PAKET]             log galat terakhir
#   bash agents/tools/hp.sh matikan
# Bila lebih dari satu perangkat tersambung, wajib isi env HP: HP=emulator-5554 bash agents/tools/hp.sh foto a.png
# Emulator lain mungkin sedang dipakai proyek lain, jadi alat ini tidak pernah memilih sendiri.
export MSYS_NO_PATHCONV=1
SDK="${ANDROID_HOME:-$LOCALAPPDATA/Android/Sdk}"; ADB="$SDK/platform-tools/adb"; EMU="$SDK/emulator/emulator"
adb() { "$ADB" ${HP:+-s "$HP"} "$@"; }
tersambung() { "$ADB" devices | tr -d '\r' | awk '$2 == "device" {print $1}'; }
case "$1" in buka | pasang | foto | rekam | galat | matikan)
  if [ -z "$HP" ]; then
    [ "$(tersambung | wc -l)" = 1 ] || { echo "Tersambung: $(tersambung | tr '\n' ' '). Pilih satu lewat env HP."; exit 2; }
    HP="$(tersambung)"
  fi ;;
esac
case "$1" in
  daftar) "$ADB" devices -l; echo "emulator:"; "$EMU" -list-avds ;;
  nyalakan)
    N="${2:?sebut nama emulator, lihat: hp.sh daftar}"; P=5554
    while "$ADB" devices | grep -q "emulator-$P"; do P=$((P + 2)); done
    HP="emulator-$P"; echo "menyalakan $N di $HP"
    ("$EMU" -avd "$N" -port "$P" -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect > /dev/null 2>&1 &)
    for _ in $(seq 1 100); do sleep 1; [ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && break; done
    [ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] || { echo "belum siap sesudah 100 detik; cek memori laptop"; exit 1; }
    adb shell svc power stayon true; adb shell wm dismiss-keyguard; echo "siap: HP=$HP, $(adb shell getprop ro.product.cpu.abi)" ;;
  pasang)
    ABI="$(adb shell getprop ro.product.cpu.abi | tr -d '\r')"
    unzip -l "$2" | grep -q "lib/$ABI/libapp.so" || { echo "APK ini tidak memuat pustaka $ABI. Bangun ulang untuk arsitektur itu."; exit 1; }
    adb install -r --abi "$ABI" "$(cygpath -w "$2" 2>/dev/null || echo "$2")" ;;
  buka) adb shell monkey -p "$2" -c android.intent.category.LAUNCHER 1 > /dev/null 2>&1 && echo "dibuka: $2" ;;
  foto) adb exec-out screencap -p > "$2" && ls -la "$2" ;;
  rekam) adb shell screenrecord --time-limit "${3:-8}" /sdcard/rekam.mp4 && adb pull /sdcard/rekam.mp4 "$(cygpath -w "$2" 2>/dev/null || echo "$2")" && adb shell rm /sdcard/rekam.mp4 ;;
  galat) adb logcat -d -t 2000 '*:E' | grep -iE "${2:-flutter|AndroidRuntime}" | tail -40 ;;
  matikan) adb emu kill ;;
  *) sed -n 2,12p "$0"; exit 2 ;;
esac
