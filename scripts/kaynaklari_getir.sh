#!/usr/bin/env bash
# Dış kaynakların sabitlenmiş sürümlerini önbelleğe indirir (sadece okuma amaçlı klon).
# Kullanım: bash scripts/kaynaklari_getir.sh [cinecode|awesome|hepsi]
# Hedef: ${VIDEO_LAB_CACHE:-~/.cache/video-lab}/<ad>
# Not: indirilen kodu çalıştırmak ayrı bir karardır ve kullanıcının onayını ister.
set -euo pipefail

onbellek="${VIDEO_LAB_CACHE:-$HOME/.cache/video-lab}"
mkdir -p "$onbellek"
secim="${1:-hepsi}"

getir() {
  local ad="$1" url="$2" commit="$3"
  local hedef="$onbellek/$ad"
  if [ -d "$hedef/.git" ] && [ "$(git -C "$hedef" rev-parse HEAD 2>/dev/null)" = "$commit" ]; then
    echo "$ad: zaten hazır ($hedef, ${commit:0:7})"
    return
  fi
  rm -rf "$hedef"
  git init -q "$hedef"
  git -C "$hedef" remote add origin "$url"
  # Sabit commit'i sığ olarak çek; sunucu izin vermezse dalın son halini çekip commit'e geç
  if ! GIT_LFS_SKIP_SMUDGE=1 git -C "$hedef" fetch -q --depth 1 origin "$commit" 2>/dev/null; then
    GIT_LFS_SKIP_SMUDGE=1 git -C "$hedef" fetch -q --depth 50 origin
  fi
  GIT_LFS_SKIP_SMUDGE=1 git -C "$hedef" -c advice.detachedHead=false checkout -q "$commit"
  echo "$ad: indirildi ($hedef, ${commit:0:7})"
}

case "$secim" in
  cinecode|hepsi) getir cinecode https://github.com/sarpstar/cinecode 67f9807112b97ae253d4a5f0eccaccc46c3b2633 ;;&
  awesome|hepsi) getir awesome-opus5-5-videos https://github.com/yihui-dev/awesome-opus5-5-videos 92aee2f586ac0715cb3cbcb6384834f98a33383d ;;
  cinecode) ;;
  *) echo "Kullanım: bash scripts/kaynaklari_getir.sh [cinecode|awesome|hepsi]" >&2; exit 1 ;;
esac
