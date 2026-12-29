#!/data/data/com.termux/files/usr/bin/bash
pkg update -y && pkg install python git android-tools termux-api -y
pip install requests edge-tts pypdf fpdf2
mkdir -p ~/nova-os-agent/data ~/.termux/boot
cp -f ~/nova-os-agent/start_daemon.sh ~/.termux/boot/start_nova.sh
chmod +x ~/nova-os-agent/start_daemon.sh ~/.termux/boot/start_nova.sh
echo "Install complete! Add GEMINI_API_KEY to .env and run: python main.py"
