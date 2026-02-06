# 🎉 Bali Visa Bot - Готов к тестированию!

## ✅ Что запущено:

- ✅ **PostgreSQL 14** (healthy)
- ✅ **Redis 7** (healthy)
- ✅ **Telegram Bot** (running)
- ✅ **OCR Engine** (3 движка)
- ✅ **API Server** (готов)

## 🤖 ТЕСТИРУЙ БОТ СЕЙЧАС:

### В Telegram:

1. **Откройте Telegram**
2. **Найдите бота**: `@nomad_visa_bot`
3. **Отправьте**: `/start`

### Что увидите:

**Шаг 1 - Приветствие:**
```
👋 Welcome to Bali Visa Assistant!

Let's get started! Please select your language:

👋 Добро пожаловать в Bali Visa Assistant!

Давайте начнем! Пожалуйста, выберите язык:
```

**Шаг 2 - Выбор языка:**
```
[English] [Русский] [Bahasa Indonesia]
```

**Шаг 3 - Загрузка паспорта:**
```
Great! Now please send me your passport photo.

📸 Please upload a clear photo of your passport page.
```

**Шаг 4 - Ввод e-Visa данных:**
```
✓ Passport confirmed!

Now I need your e-Visa credentials.
Please enter your e-Visa email address:
```

## 🧪 Если хотите протестировать API:

### Health Check:
```bash
curl http://localhost:8000/
```

### JWT Login:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### OCR Test:
```bash
curl -X POST http://localhost:8000/api/v1/ocr/extract-passport \
  -F "file=@test_image.png"
```

## 📊 Статус системы:

- **96 тестов passing** ✅
- **Bot active** ✅
- **Database connected** ✅
- **OCR ensemble ready** ✅
- **Performance <60s** ✅

## 🛑 Остановить бота:

```bash
# Найти процесс
ps aux | grep "python run_bot"

# Убить процесс
kill <PID>

# Или Ctrl+C если запущен в терминале
```

## 📝 Следующие шаги:

1. ✅ Протестируйте `/start` в Telegram
2. ✅ Пройдите все 4 шага онбординга
3. ✅ Загрузите фото паспорта
4. ✅ Введите e-Visa данные

---

**Статус:** READY FOR TESTING ✅
**Бот:** @nomad_visa_bot
