# Job Agent — Quraşdırma Təlimatı

## 1. Asılılıqları quraşdır

```
install.bat
```
və ya terminal ilə:
```
python -m pip install "numpy>=1.26" requests beautifulsoup4 lxml markdownify pydantic regex tls-client pandas
python -m pip install python-jobspy --no-deps
```

---

## 2. Telegram Bot yarat

1. Telegramda **@BotFather**-a get
2. `/newbot` yaz
3. Bot adı ver (məs: `Lachin Job Agent`)
4. Username ver (məs: `lachin_jobs_bot`)
5. **Token** al — `config.json`-a `bot_token`-ə yapışdır

**Chat ID almaq:**
1. Botuna `/start` yaz
2. Brauzerdə bu URL-i aç:
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
3. `"chat":{"id": XXXXXXXXX}` — bu rəqəmi `chat_id`-ə yaz

---

## 3. Gmail App Password yarat

1. Google hesabına gir → **Security**
2. **2-Step Verification** aktiv et
3. **App passwords** → `Mail` + `Windows Computer` seç
4. 16-rəqəmli şifrəni `config.json`-da `sender_password`-ə yapışdır

---

## 4. config.json-u doldur

```json
{
  "telegram": {
    "enabled": true,
    "bot_token": "1234567890:AAF...",     <- BotFather-dan aldığın token
    "chat_id": "123456789"               <- Öz chat ID-n
  },
  "email": {
    "enabled": true,
    "sender_password": "abcd efgh ijkl mnop"  <- Gmail App Password
  }
}
```

---

## 5. Test et

```
python main.py
```

---

## 6. Hər gün avtomatik işlət

```
setup_scheduler.bat
```
(Administrator olaraq işlət)

Agent hər gün saat **09:00**-da avtomatik işləyəcək.

---

## Platformalar

| Platform | Region |
|---|---|
| LinkedIn | Global |
| Indeed | Global |
| Glassdoor | Global |
| boss.az | Azərbaycan |
| ish.az | Azərbaycan |
| xing.com | Avropa / DACH |

## Axtarış açar sözləri (config.json-da dəyişə bilərsiniz)

- 3D Visualizer
- CGI Artist
- Architectural Visualization
- Architectural Renderer
- 3D Rendering Artist
