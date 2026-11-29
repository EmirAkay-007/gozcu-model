#!/usr/bin/env bash
# Bütün ölçümleri çalıştırır ve sonuçları tek bir .tar.gz dosyasında toplar.
# Repo kökünden:  bash board/run_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv-board/bin/activate
OUT="results/$(hostname)_$(date +%Y%m%d_%H%M)"
mkdir -p "$OUT"
echo "== 1/3 sistem bilgisi";   bash board/sysinfo.sh > "$OUT/sysinfo.txt" 2>&1
echo "== 2/3 sınıflandırıcı (yaklaşık 5-10 dk)"
python board/bench_cls.py --models models/v0 --out "$OUT" 2>&1 | tee "$OUT/bench_cls.txt"
echo "== 3/3 algı hattı aşamaları (yaklaşık 2-5 dk)"
python board/bench_pipeline.py --out "$OUT" --cls-json "$OUT/bench_cls.json" 2>&1 | tee "$OUT/bench_pipeline.txt"
bash board/sysinfo.sh > "$OUT/sysinfo_after.txt" 2>&1
tar czf "$OUT.tar.gz" -C results "$(basename "$OUT")"
echo
echo "BİTTİ. Emir'e gönderilecek dosya: $OUT.tar.gz"
