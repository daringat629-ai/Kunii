# Правила для ИИ-ассистента в BotBox

- Ключи лежат в ~/botbox/secrets.env. НЕ читать, НЕ выводить, НЕ копировать этот файл.
- Список доступных имён ключей: `curl -s 127.0.0.1:8787/api/keys`
- Новый бот = папка ~/botbox/bots/<имя>/ с bot.json:
  `{"cmd": "python main.py", "env": ["TG_TOKEN", "OPENROUTER_KEY"], "restart": true}`
- В коде бота ключи брать только из окружения: `os.environ["TG_TOKEN"]`. Никогда не печатать их.
- Управление: POST 127.0.0.1:8787/api/start|stop|restart с {"name": "<имя>"}
- Логи (ключи замаскированы): GET 127.0.0.1:8787/api/logs/<имя>
