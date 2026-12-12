# 📚 Tree Evolution Simulation - Индекс документации

## 🎯 Начните с этого

### Для быстрого старта
1. **[QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md)** ← **ПРОЧИТАЙТЕ ПЕРВЫМ**
   - 5 минут на установку
   - Linux Debian фокус
   - Пошаговые инструкции

2. **[README.md](README.md)** ← Основная документация
   - Общее описание проекта
   - Установка для всех платформ
   - Контролы и конфигурация

### Для разработчиков
3. **[ARCHITECTURE.md](ARCHITECTURE.md)** ← Дизайн система
   - Архитектура проекта
   - Описание каждого модуля
   - Вычислительная модель
   - Граничные условия

4. **[STATUS.md](STATUS.md)** ← Текущий статус
   - Завершённые компоненты
   - Статистика проекта
   - Следующие шаги

---

## 📖 Полный список документации

### Быстрый старт
| Файл | Для кого | Время |
|------|----------|-------|
| [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md) | Пользователей Linux | 5 мин |
| [README.md](README.md) | Новичков | 15 мин |

### Архитектура и дизайн
| Файл | Содержание | Объём |
|------|-----------|-------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Полная архитектура системы | 450+ строк |
| [ETAP_1_COMPLETE.md](ETAP_1_COMPLETE.md) | Детальный отчёт ЭТАП 1 | Полный |
| [ETAP_1_SUMMARY.md](ETAP_1_SUMMARY.md) | Краткий итоговый отчёт | Краткий |

### Отчёты и статус
| Файл | Содержание |
|------|-----------|
| [REPORT.md](REPORT.md) | Финальный отчёт проекта |
| [STATUS.md](STATUS.md) | Текущий статус проекта |

### Конфигурация и инструменты
| Файл | Назначение |
|------|-----------|
| [requirements.txt](requirements.txt) | Зависимости Python |
| [pyproject.toml](pyproject.toml) | Конфиг инсталляции |
| [setup_env.sh](setup_env.sh) | Инициализация venv (Linux) |
| [setup_env.bat](setup_env.bat) | Инициализация venv (Windows) |
| [Makefile](Makefile) | Команды разработки |

### Лицензия
| Файл |
|------|
| [LICENSE](LICENSE) - MIT |

---

## 🗂️ Структура исходного кода

### Основные модули
```
src/
├── genome.py          # Генетическая система
├── energy.py          # Система энерги
├── tree.py            # Объект дерева
├── simulation.py      # Главный цикл
├── render.py          # Pygame визуализация
├── stats.py           # Статистика
├── persistence.py     # Сохранение генома
└── main.py            # Entry point
```

**Больше деталей:** см. [ARCHITECTURE.md](ARCHITECTURE.md#модули)

### Тесты
```
tests/
├── test_genome.py     # 13 тестов
├── test_energy.py     # 12 тестов
├── test_simulation.py # 12 тестов
└── test_stats.py      # 12 тестов
```

**Итого:** 49 тестов, все пройдены ✓

---

## 🚀 Быстрые ссылки

### Linux Debian пользователи
```bash
bash setup_env.sh && source venv/bin/activate && python src/main.py
```
→ Подробнее: [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md)

### Windows пользователи
```cmd
setup_env.bat && venv\Scripts\activate.bat && python src/main.py
```
→ Подробнее: [README.md](README.md#installation)

### Запуск тестов
```bash
source venv/bin/activate && pytest tests/ -v
```
→ Подробнее: [STATUS.md](STATUS.md#проверка-качества)

### Анализ архитектуры
→ Прочитайте: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 📊 Статистика проекта

| Метрика | Значение |
|---------|----------|
| Строк кода | 960 |
| Строк документации | 1300+ |
| Тестов | 49 |
| Покрытие кода | 55% |
| Модулей | 8 |
| Платформ | 3 (Windows, Linux, macOS) |
| Зависимостей | 4 |

→ Больше деталей: [STATUS.md](STATUS.md#метрики)

---

## ❓ Часто задаваемые вопросы

### Где начать?
1. Прочитайте [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md) или [README.md](README.md)
2. Установите проект
3. Запустите `python src/main.py`

### Как работает система энергии?
→ См. [ARCHITECTURE.md#система-энергии](ARCHITECTURE.md#2-energypy---система-энергии)

### Какие параметры генома?
→ См. [ARCHITECTURE.md#генетическая-система](ARCHITECTURE.md#1-genomepy---генетическая-система)

### Как запустить тесты?
→ Команда: `pytest tests/ -v`  
→ Больше: [STATUS.md#проверка-качества](STATUS.md#проверка-качества)

### Как сохранить симуляцию?
→ Нажмите `S` в окне симуляции  
→ Файлы сохранятся в `data/saved_genomes/`  
→ Подробнее: [QUICKSTART_DEBIAN.md#структура-файлов-сохранений](QUICKSTART_DEBIAN.md#структура-файлов-сохранений)

### Как изменить параметры симуляции?
→ Отредактируйте `src/main.py`  
→ Или передайте в `TreeEvolutionApp(...)`  
→ Параметры описаны: [README.md#configuration](README.md#configuration)

### Как добавить новую функцию?
→ Инструкции в [STATUS.md#добавление-новой-функции](STATUS.md#добавление-новой-функции)

### Какие требования к системе?
→ Только Python 3.8+ и pygame-ce  
→ Полный список: [README.md#system-requirements](README.md#system-requirements)

---

## 🔄 Навигация по документам

### По уровню детализации

**Новичок?**
1. [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md) или [README.md](README.md)
2. [STATUS.md](STATUS.md) - краткий обзор
3. [ARCHITECTURE.md](ARCHITECTURE.md) - если хочется больше деталей

**Разработчик?**
1. [ARCHITECTURE.md](ARCHITECTURE.md) - архитектура
2. Исходный код `src/` - реализация
3. Тесты `tests/` - примеры использования

**Менеджер/Владелец?**
1. [REPORT.md](REPORT.md) - финальный отчёт
2. [STATUS.md](STATUS.md) - статус проекта
3. [ETAP_1_COMPLETE.md](ETAP_1_COMPLETE.md) - результаты

---

## 📞 Контакты и поддержка

### Если что-то не работает:
1. Прочитайте [README.md#troubleshooting](README.md#troubleshooting)
2. Прочитайте [QUICKSTART_DEBIAN.md#возможные-проблемы-на-linux](QUICKSTART_DEBIAN.md#возможные-проблемы-на-linux)
3. Запустите тесты: `pytest tests/ -v`
4. Проверьте логи консоли

### Если хотите расширить:
1. Прочитайте [ARCHITECTURE.md](ARCHITECTURE.md)
2. Добавьте функцию в `src/`
3. Добавьте тесты в `tests/`
4. Запустите `pytest tests/ -v`

---

## 📋 Завершённые компоненты

✅ Генетическая система - готова  
✅ Система энергии - готова  
✅ Деревья (рост/размножение) - готовы  
✅ Визуализация - готова  
✅ Статистика - готова  
✅ Сохранение генома - готово  
✅ Главное приложение - готово  
✅ 49 тестов - пройдены  

→ Полный статус: [STATUS.md](STATUS.md#готовность-к-использованию)

---

## 🎯 Следующие этапы

**ETAP 2** (рекомендуется):
- Оптимизация производительности
- Графики статистики в реал-тайм
- Расширенный UI

**ETAP 3** (опционально):
- Новые механики (сезонность, хищники)
- Расширенная эволюция

**ETAP 4** (опционально):
- Docker контейнер
- Веб-интерфейс

→ Больше деталей: [REPORT.md#следующие-шаги-etap-2](REPORT.md#🔄-следующие-шаги-etap-2)

---

## 🎓 Образовательные ресурсы

### Понять генетику:
- [ARCHITECTURE.md#1-genomepy](ARCHITECTURE.md#1-genomepy---генетическая-система)
- Код: [src/genome.py](src/genome.py)
- Тесты: [tests/test_genome.py](tests/test_genome.py)

### Понять энергию:
- [ARCHITECTURE.md#2-energypy](ARCHITECTURE.md#2-energypy---система-энергии)
- Код: [src/energy.py](src/energy.py)
- Тесты: [tests/test_energy.py](tests/test_energy.py)

### Понять симуляцию:
- [ARCHITECTURE.md#4-simulationpy](ARCHITECTURE.md#4-simulationpy---главный-цикл)
- Код: [src/simulation.py](src/simulation.py)
- Тесты: [tests/test_simulation.py](tests/test_simulation.py)

---

**Последнее обновление:** 2026-12-12  
**Версия:** 0.1.0  
**Статус:** ✅ ETAP 1 Complete
