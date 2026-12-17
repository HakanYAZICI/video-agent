#!/usr/bin/env bash
# Kod sahneleri için JavaScript kütüphanesini npm'den sabit sürümle indirir: vendor/js/<paket>@<sürüm>/
# Sadece build/, dist/, lisans ve package.json alınır (örnek ve kaynak klasörleri alınmaz).
#
# Kullanım: bash scripts/kutuphane_getir.sh three@0.170.0 [gsap@3.12.5 ...]
# Sayfada (kod_render.cjs sayfayı http://kod.yerel/ altından açar, kök video-lab klasörüdür):
#   <script type="importmap">{"imports": {"three": "/vendor/js/three@0.170.0/build/three.module.js"}}</script>
#   <script src="/vendor/js/gsap@3.12.5/dist/gsap.min.js"></script>
set -euo pipefail

kok="$(cd "$(dirname "$0")/.." && pwd)"
[ "$#" -gt 0 ] || { echo "Kullanım: bash scripts/kutuphane_getir.sh paket@sürüm [...]" >&2; exit 1; }

for paket in "$@"; do
  case "$paket" in
    *@[0-9]*) ;;
    *) echo "Sürüm ver: $paket@<sürüm> (ör. three@0.170.0)" >&2; exit 1 ;;
  esac
  hedef="$kok/vendor/js/$paket"
  if [ -f "$hedef/package.json" ]; then
    echo "$paket: zaten var (vendor/js/$paket)"
    continue
  fi
  gecici="$(mktemp -d)"
  trap 'rm -rf "$gecici"' EXIT
  # npm pack sadece paketi indirir; kurulum betiği çalıştırmaz
  (cd "$gecici" && npm pack --silent "$paket" > /dev/null)
  tar -xzf "$gecici"/*.tgz -C "$gecici"
  mkdir -p "$hedef"
  for parca in build dist; do
    if [ -d "$gecici/package/$parca" ]; then cp -R "$gecici/package/$parca" "$hedef/"; fi
  done
  cp "$gecici"/package/package.json "$hedef/"
  cp "$gecici"/package/LICENSE* "$gecici"/package/license* "$hedef/" 2>/dev/null || true
  rm -rf "$gecici"
  trap - EXIT
  echo "$paket: indirildi (vendor/js/$paket, $(du -sh "$hedef" | cut -f1))"
done
