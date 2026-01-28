# 🧪 Локальные тесты vs Docker тесты - Сравнение

**Дата:** 2026-01-28
**Вопрос:** Какие ограничения при запуске тестов не в Docker, а в локальном окружении?

---

## 📊 Сравнение подходов

### Local Tests (make test-local)

**Как работает:**
- Тесты запускаются напрямую на вашем компьютере
- Используют установленный Python и библиотеки
- БД и Redis могут быть в Docker

**Плюсы:**
- ✅ **Быстро** (5-30 секунд vs 5-10 минут)
- ✅ **Легко отлаживать** - работает с pdb, ipdb, VS Code debugger
- ✅ **Меньше ресурсов** - не требует Docker overhead
- ✅ **Простота** - обычный pytest, ничего особенного

**Минусы:**
- ⚠️ Нужно установить зависимости локально (`pip install`)
- ⚠️ Версии библиотек могут отличаться от Docker
- ⚠️ Окружение (ОС, системные библиотеки) может отличаться

**Ограничения:**
```python
# ❌ НЕ работает в local tests (нет Docker контейнера)
docker_client.containers.get("postgres")

# ✅ Работает в обоих случаях (обычный Python код)
def test_add_numbers():
    assert add(1, 2) == 3
```

---

### Docker Tests (make test-docker)

**Как работает:**
- Тесты запускаются ВНУТРИ Docker контейнера
- Полностью идентичное production окружение
- Все зависимости в контейнере

**Плюсы:**
- ✅ **Production-like** - 100% идентично окружению
- ✅ **Изоляция** - ничего не устанавливается на хост
- ✅ **Надёжность** - никаких сюрпризов с версиями

**Минусы:**
- ❌ **Медленно** - 5-10 минут на сборку + запуск
- ❌ **Сложно отлаживать** - нужен специальный setup для debugger
- ❌ **Много ресурсов** - CPU/RAM на Docker
- ❌ **Пересборка** - каждое изменение зависимостей = пересборка

---

## 🎯 Практические ограничения

### Что НЕ работает в Local Tests

#### 1. Тесты с Docker-in-Docker
```python
# ❌ Не работает локально
def test_docker_operations():
    client = docker.from_env()
    client.containers.run("postgres")
```

#### 2. Тесты с системными библиотеками
```python
# ⚠️ Может работать по-разному
import cv2
import pytesseract

# На хосте: Tesseract 4.1
# В Docker: Tesseract 5.0
# Результаты OCR могут отличаться!
```

#### 3. Тесты с путями к файлам
```python
# ❌ Разные пути
def test_file_operations():
    # Local: /home/user/project/uploads/file.jpg
    # Docker: /app/telegram_bot/uploads/file.jpg
```

#### 4. Тесты с environment variables
```python
# ⚠️ Нужно настроить .env
os.getenv("TELEGRAM_BOT_TOKEN")  # None если не настроен
```

---

### Что ЛУЧШЕ работает в Local Tests

#### 1. Unit тесты бизнес-логики
```python
# ✅ Идеально для local
def test_passport_validation():
    passport = PassportData(
        passport_number="A1234567",
        given_name="JOHN",
        surname="DOE"
    )
    assert passport.is_valid() == True
```

#### 2. Тесты с mock'ами
```python
# ✅ Идеально для local
@patch('telegram_bot.database.db_session')
def test_user_creation(mock_db):
    create_user("John")
    mock_db.add.assert_called_once()
```

#### 3. Тесты API endpoints (без внешних зависимостей)
```python
# ✅ Хорошо работает
from fastapi.testclient import TestClient

def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
```

---

## 🚀 Рекомендуемая стратегия

### 80% тестов - Local (быстро!)

```bash
# Юнит тесты
make test-unit

# Быстрые интеграционные тесты с mocks
make test-fast

# Покрытие кода
make test-coverage
```

**Что тестировать:**
- Бизнес-логика (validation, calculations)
- API endpoints (с TestClient)
- Database operations (с тестовой БД или mock)
- Handlers и сервисы (с mocks)

---

### 20% тестов - Docker (надёжно!)

```bash
# Только перед релизом
make test-docker
```

**Что тестировать:**
- OCR с реальными изображениями (проверить точность)
- Интеграция с внешними API (если нужны реальные вызовы)
- End-to-end сценарии
- Performance тесты

---

## 🔧 Как минимизировать ограничения

### 1. Использовать test database

```python
# tests/conftest.py
@pytest.fixture
def test_db():
    # Используем ту же БД, что и Docker контейнеры
    engine = create_engine("postgresql://visabot:changeme@localhost:5432/visabot_test")
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
```

### 2. Использовать mocks для внешних зависимостей

```python
@patch('OCR.passport_ocr.pytesseract.image_to_string')
def test_ocr_with_mock(mock_ocr):
    mock_ocr.return_value = "PASSPORT\nA1234567\nJOHN DOE"
    result = extract_passport_data("fake.jpg")
    assert result.passport_number == "A1234567"
```

### 3. Единый requirements.txt

```bash
# Чтобы версии совпадали
pip install -r telegram_bot/requirements.txt

# Или даже лучше: создать dev requirements
pip install -r requirements-dev.txt
```

### 4. Environment variables в .env.test

```bash
# .env.test
TELEGRAM_BOT_TOKEN=test_token
DATABASE_URL=postgresql://visabot:changeme@localhost:5432/visabot_test
REDIS_URL=redis://localhost:6379/1
```

---

## 📋 Чек-лист: Когда использовать Local vs Docker

### ✅ Используйте Local Tests когда:

- [ ] Тестируете бизнес-логику
- [ ] Тестируете API с TestClient
- [ ] Используете mocks для внешних зависимостей
- [ ] Нужно быстрое время отклика
- [ ] Отлаживаете с debugger

### ✅ Используйте Docker Tests когда:

- [ ] Тестируете OCR с реальными изображениями
- [ ] Проверяете интеграцию со внешними API
- [ ] Готовите релиз (pre-production checks)
- [ ] Тестируете performance
- [ ] Нужно точное воспроизведение production

---

## 🎯 Практический пример

### Сценарий: Тестирование OCR функции

#### Local Test (быстрая проверка логики)
```python
# tests/unit/test_ocr_logic.py
def test_parse_passport_number():
    text = "PASSPORT\nA1234567\nJOHN DOE"
    result = parse_passport_text(text)
    assert result.passport_number == "A1234567"
    assert result.given_name == "JOHN"
```
**Время:** 0.1 секунда

#### Docker Test (реальная OCR)
```python
# tests/integration/test_ocr_real.py
def test_extract_from_real_image():
    result = extract_passport_data("test_passport.jpg")
    assert result.passport_number == "A1234567"
    assert result.confidence > 0.85
```
**Время:** 5-10 секунд (но точная проверка!)

---

## 📊 Итоговая таблица

| Характеристика | Local Tests | Docker Tests |
|----------------|-------------|--------------|
| **Скорость** | ⚡ 5-30 сек | 🐌 5-10 мин |
| **Отладка** | ✅ Легко | ⚠️ Сложно |
| **Точность** | ⚠️ Хорошо | ✅ Отлично |
| **Ресурсы** | ✅ Мало | ❌ Много |
| **Setup** | ⚠️ pip install | ✅ docker-compose |
| **Использовать** | 80% времени | 20% времени |

---

## 💡 Best Practices

### 1. Комбинируйте подходы
```bash
# Разработка: local tests
make test-local

# Перед коммитом: local tests + lint
make check

# Перед пушем: все тесты (если серьёзные изменения)
make test-docker
```

### 2. Пишите изолированные тесты
```python
# ❌ Плохо: зависит от Docker
def test_something():
    client = docker.from_env()

# ✅ Хорошо: изолировано
def test_something():
    with mock_docker_client():
        result = my_function()
```

### 3. Используйте pytest marks
```python
@pytest.mark.unit
def test_fast_logic():
    pass

@pytest.mark.integration
@pytest.mark.slow
def test_real_ocr():
    pass

# Запускать только быстрые
make test-fast  # pytest -m "not slow"
```

---

## 🎯 Вывод

**Local tests НЕ имеют критических ограничений** для 80% случаев:
- ✅ Юнит тесты
- ✅ API тесты
- ✅ Логика с mocks
- ✅ Валидация данных

**Docker tests НУЖНЫ только для:**
- Реальной OCR (изображения)
- Внешних интеграций
- Performance тестов
- Pre-production проверок

**Рекомендация:** Используйте local tests для разработки, Docker tests - перед релизом.

---

**Дата:** 2026-01-28
**Статус:** ✅ Production Ready
