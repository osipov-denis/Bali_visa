# Timestamp в логах операций

## Метод 1: Автоматический префикс (рекомендуется)

```bash
# В .bashrc или добавить перед командой:
export PS1='\t \u@\h:\w\$ '

# Или использовать префикс с date:
echo "[$(date +%H:%M:%S)] Старт операции" && docker-compose ps
```

## Метод 2: Inline timestamp (для моих Bash tools)

```bash
# Команда с timestamp:
docker-compose logs --tail=10 | while read line; do echo "[$(date +%H:%M:%S)] $line"; done
```

## Метод 3: Запуск через утилиту

```bash
# Установить ts из moreutils:
apt-get install moreutils  # Linux
# или использовать в Git Bash

# Использование:
docker-compose logs | ts '[%H:%M:%S]'
```

## Метод 4: Для Python скриптов

```python
import logging
logging.basicConfig(
    format='%(asctime)s %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
```

## Для Claude Code (рекомендация)

Просто добавляй `echo "$(date +%H:%M:%S) - Описание"` перед командой:

```bash
echo "$(date +%H:%M:%S) - Проверка контейнеров" && docker-compose ps
```

**Или я могу добавлять timestamp в description каждого Bash вызова автоматически!**
