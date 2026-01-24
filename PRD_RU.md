# Product Requirements Document: Visa Assistant Bot (RU)

**СТАТУС:** 🔄 В ПРОЦЕССЕ ПЕРЕВОДА

---

## 📝 Временная заметка

Полный перевод PRD на русский язык находится в работе. Пока это не завершено, используйте:

1. **[README_RU.md](README_RU.md)** - краткая русская документация с основными секциями
2. **[PRD.md](PRD.md)** - полная версия на английском (основной документ)

---

## Что переведено

- ✅ [README_RU.md](README_RU.md) - краткое описание проекта
  - Описание
  - Бизнес-цели
  - Архитектура
  - Структура проекта
  - Быстрый старт
  - Текущий статус
  - Процесс разработки

## Что требует перевода

- 🔄 Полный PRD.md (все 6 секций + Appendix)
  - Section 1: Overview
  - Section 2: Business Goals & Success Metrics
  - Section 3: MVP Scope & Roadmap
  - Section 4: User Flows & Requirements (29 user stories)
  - Section 5: Technical Architecture
  - Section 6: Risks & Mitigation
  - Appendix

---

## Как завершить перевод

### Опция 1: Автоматический перевод через AI

```bash
# Использовать Claude Code или другой AI-инструмент
claude --permission-mode acceptEdits "@PRD.md Translate this entire document to Russian, keeping technical terms in English where appropriate. Save as PRD_RU.md. Preserve all code blocks, mermaid diagrams, and formatting."
```

### Опция 2: Ручной перевод по секциям

1. Откройте PRD.md
2. Для каждой секции:
   - Переведите заголовки
   - Переведите body text
   - Оставьте код и технические термины на английском
   - Переведите комментарии в mermaid диаграммах
3. Сохраните как PRD_RU.md

### Опция 3: Использовать существующий README_RU.md как основу

Файл README_RU.md уже содержит ключевые секции в сжатом виде:
- Описание проекта
- Бизнес-цели и метрики
- Архитектура и технологии
- Структура проекта
- Процесс разработки

Можно расширить его, добавив детали из PRD.md.

---

## Приоритет перевода

**Критичные секции (перевести в первую очередь):**
1. Section 1: Overview - общее понимание проекта
2. Section 3: MVP Scope - что в MVP, что нет
3. Section 4: User Stories - требования к функциям

**Средний приоритет:**
4. Section 2: Business Goals - метрики и монетизация
5. Section 6: Risks - риски и смягчение

**Низкий приоритет (можно оставить на английском):**
6. Section 5: Technical Architecture - технические детали
7. Appendix - справочная информация

---

## Временное решение

**До завершения полного перевода используйте:**

### Для быстрого старта
→ [README_RU.md](README_RU.md)

### Для детального понимания
→ [PRD.md](PRD.md) (English)

### Для анализа кода
→ [CODE_INVENTORY.md](CODE_INVENTORY.md) (English with Russian comments)

### Для тестов
→ [TDD_SPECS.md](TDD_SPECS.md) (English)

### Для отслеживания прогресса
→ [progress.txt](progress.txt) (Mixed RU/EN)

---

## TODO

- [ ] Перевести Section 1: Overview
- [ ] Перевести Section 2: Business Goals
- [ ] Перевести Section 3: MVP Scope
- [ ] Перевести Section 4: User Stories (29 stories)
- [ ] Перевести Section 5: Technical Architecture
- [ ] Перевести Section 6: Risks & Mitigation
- [ ] Перевести Appendix
- [ ] Вычитать и проверить форматирование
- [ ] Обновить ссылки в README_RU.md

---

**Оценка времени:** 4-6 часов для полного перевода
**Приоритет:** P2 (средний - можно работать с английской версией)
**Назначено:** Unassigned

---

*Создано: 2026-01-24*
*Статус: TODO - не блокирует разработку*
