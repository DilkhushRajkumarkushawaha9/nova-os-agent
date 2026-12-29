#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
pkill -f "nova-os-agent/core/daemon.py" 2>/dev/null
nohup python ~/nova-os-agent/core/daemon.py > ~/nova-os-agent/data/daemon.log 2>&1 &
echo "NOVA Background Daemon Started (PID: $!)"
