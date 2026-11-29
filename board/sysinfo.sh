#!/usr/bin/env bash
# Ölçümün yapıldığı koşulları kaydeder (sıcaklık, frekans, yük, sürümler).
echo "### tarih";        date -Is
echo "### sistem";       uname -a; grep PRETTY_NAME /etc/os-release; python3 --version
echo "### cpu";          nproc; lscpu | grep -E "Model name|CPU max MHz|CPU min MHz" || true
echo "### frekans (kHz) ve governor"
for c in /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do
  echo "$(basename $(dirname $c)) $(cat $c/scaling_cur_freq 2>/dev/null) max=$(cat $c/scaling_max_freq 2>/dev/null) gov=$(cat $c/scaling_governor 2>/dev/null)"
done
echo "### sıcaklık (m°C)"
for z in /sys/class/thermal/thermal_zone*; do echo "$(cat $z/type 2>/dev/null) $(cat $z/temp 2>/dev/null)"; done
echo "### bellek";       free -m
echo "### disk";         df -h "$HOME" | tail -1
echo "### yük";          uptime
echo "### en çok CPU kullanan 8 süreç"; ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -9
echo "### çalışan docker konteynerleri (App Lab uygulamaları)"; docker ps --format '{{.Names}} {{.Status}}' 2>/dev/null || echo "docker yok/erişim yok"
