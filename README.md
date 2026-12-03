# Telegram Comment Bot для Android

Локальный мониторинг Telegram-каналов на Android через Termux и Telethon.

## Важно
- Используйте проект только в каналах, где владелец/администратор разрешил мониторинг и участие в обсуждении.
- Скрипт не гарантирует публикацию первым: скорость зависит от Telegram, сети и других участников.
- Это не APK. Процесс работает на телефоне и может быть остановлен Android в фоне.
- Не передавайте никому Telegram-код, пароль 2FA, API Hash или файл сессии.
- Сначала используйте режим наблюдения: `auto_comment: false`.

## Установка
1. Установите Termux из [F-Droid](https://f-droid.org/packages/com.termux/) или официального репозитория Termux.
2. В Termux выполните:
   ```bash
   pkg update -y
   pkg install git python -y
   git clone https://github.com/vadimcehov387-cell/-androidrr.git
   cd -- -androidrr
   pip install -r requirements.txt
   cp bot/config.example.json bot/config.json
   ```
3. Получите API ID и API Hash на [my.telegram.org](https://my.telegram.org).
4. Заполните `bot/config.json`, указав только каналы с разрешением владельца.
5. Запустите:
   ```bash
   python bot/main.py
   ```
6. При первом запуске введите номер и код Telegram непосредственно в Termux.

## Настройки
- `api_id`, `api_hash`: данные приложения Telegram API.
- `authorized_channels`: username или ID разрешённых каналов.
- `auto_comment`: false — только обнаружение; true — отправка шаблонного комментария.
- `cooldown_seconds`: минимальный интервал между комментариями.
- `comment_template`: текст ответа.

Не добавляйте `bot/config.json` и `*.session` в Git. Они содержат секреты/данные авторизации.

## Ограничения
Telegram API не даёт боту автоматически читать любые чужие каналы без соответствующего доступа. Для мониторинга через пользовательский аккаунт используется Telethon. Ответ публикуется в привязанной группе обсуждения, если она доступна аккаунту и участие разрешено. Соблюдайте правила Telegram и не используйте проект для спама или массовых однотипных сообщений.
