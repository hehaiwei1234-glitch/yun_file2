#!/usr/bin/env bash
set -euo pipefail
mkdir -p /root/rivermind-fs
exec aria2c -c -x16 -s16 -k1M --file-allocation=none --auto-file-renaming=false -d /root/rivermind-fs -o Dajin_JX_Linglong_V1_20270102_H3_import.zip 'https://github.com/hehaiwei1234-glitch/yun_file2/releases/download/dajin-jx-linglong-v1-20270102/Dajin_JX_Linglong_V1_20270102_H3_import.zip'
