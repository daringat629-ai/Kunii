#!/data/data/com.termux/files/usr/bin/bash
# Установка BotBox в Termux
set -e
pkg install -y python
mkdir -p ~/botbox/bots ~/.termux
cp botbox.py panel.html ~/botbox/
# разрешить приложению BotBox запускать сервер через Termux
grep -q allow-external-apps ~/.termux/termux.properties 2>/dev/null || echo "allow-external-apps=true" >> ~/.termux/termux.properties
termux-reload-settings || true
# пример бота
mkdir -p ~/botbox/bots/example
cat > ~/botbox/bots/example/bot.json <<'EOF'
{"cmd": "python main.py", "env": ["DEMO_KEY"], "restart": true}
EOF
cat > ~/botbox/bots/example/main.py <<'EOF'
import os, time
while True:
    print("жив, ключ есть:", bool(os.environ.get("DEMO_KEY")), flush=True); time.sleep(30)
EOF
echo "Готово. Запуск: python ~/botbox/botbox.py  (или кнопка в приложении)"
