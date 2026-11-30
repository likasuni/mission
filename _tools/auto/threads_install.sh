#!/bin/zsh
# Threads 자동 발행을 이 Mac 에 켜요 (평일 08:30, 하루 1건). 쓰는 법: _tools/auto/threads_install.sh
# 1) 키체인·계정·게시/답글 권한 확인 → 2) 통과하면 예약(launchd) 등록. 글은 올리지 않아요.
# 끄기: launchctl bootout gui/$(id -u)/com.likasuni.threads
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PY=${LIKASUNI_PY:-$HOME/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12}
[[ -x $PY ]] || PY=/usr/bin/python3
PL=$HOME/Library/LaunchAgents/com.likasuni.threads.plist
LOG=$HOME/Library/Logs/likasuni-threads.log

echo "── 1. 권한 확인 (키체인 창이 뜨면 [항상 허용]) ──"
"$PY" "$ROOT/_tools/threads_post.py" check || { echo "\n막힌 단계가 있어 예약은 켜지 않았어요. 위 '실패' 줄을 Claude 에게 알려 주세요."; exit 1; }

echo "\n── 2. 예약 등록 (평일 08:30) ──"
mkdir -p "$HOME/Library/LaunchAgents"
{
print '<?xml version="1.0" encoding="UTF-8"?>'
print '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">'
print '<plist version="1.0"><dict>'
print '<key>Label</key><string>com.likasuni.threads</string>'
print "<key>ProgramArguments</key><array><string>$PY</string><string>$ROOT/_tools/threads_post.py</string><string>run</string></array>"
print "<key>WorkingDirectory</key><string>$ROOT</string>"
print '<key>StartCalendarInterval</key><array>'
for d in 1 2 3 4 5; do print "<dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>8</integer><key>Minute</key><integer>30</integer></dict>"; done
print '</array>'
print "<key>StandardOutPath</key><string>$LOG</string><key>StandardErrorPath</key><string>$LOG</string>"
print '<key>EnvironmentVariables</key><dict><key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string><key>TZ</key><string>Asia/Seoul</string></dict>'
print '</dict></plist>'
} > "$PL"
launchctl bootout "gui/$(id -u)/com.likasuni.threads" 2>/dev/null
launchctl bootstrap "gui/$(id -u)" "$PL" || { echo "예약 등록 실패"; exit 1; }
launchctl print "gui/$(id -u)/com.likasuni.threads" >/dev/null 2>&1 && echo "예약 켜짐: 평일 08:30 (이 Mac, 로그 $LOG)"

echo "\n── 3. 다음에 올라갈 글 (미리보기, 올리지 않음) ──"
"$PY" "$ROOT/_tools/threads_post.py" run --dry
