# 🎮 START HERE - Tree Evolution Simulation

## ✨ Добро пожаловать!

Это локальная 2D-симуляция эволюции деревьев на вертикальной сетке 128×128 ячеек.

**Статус:** ✅ ГОТОВО К ИСПОЛЬЗОВАНИЮ (ETAP 1 завершён)

---

## ⚡ Начните за 5 минут

### Самый быстрый способ:

**Linux/macOS:**
```bash
bash run.sh
```

**Windows:**
```cmd
run.bat
```

Готово! Окно откроется с работающей симуляцией.

---

### Или вручную:

**Linux Debian / macOS:**
```bash
bash setup_env.sh
source venv/bin/activate
python src/main.py
```

**Windows:**
```cmd
setup_env.bat
venv\Scripts\activate.bat
python src/main.py
```

---

## 🎮 Управление

```
SPACE  → Play / Pause
S      → Stop & Export (сохранит геномы и статистику)
Q      → Quit
```

---

## 📚 Документация

| Документ | Для кого | Время |
|----------|----------|-------|
| [QUICKSTART_DEBIAN.md](QUICKSTART_DEBIAN.md) | Linux пользователи | 5 мин |
| [README.md](README.md) | Новичков | 15 мин |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Разработчиков | 30 мин |
| [INDEX.md](INDEX.md) | Навигация по всему | 5 мин |
| [STATUS.md](STATUS.md) | Менеджеров | 10 мин |
| [REPORT.md](REPORT.md) | Полный отчёт | 20 мин |

**Просмотрите [INDEX.md](INDEX.md) для полного навигации по документам.**

---

## 🧬 Как это работает

### Генетика
Каждое дерево имеет 7 параметров генома:
- Максимальная высота
- Ширина ветвей
- Стоимость энергии
- Урожайность (эффективность)
- Хрупкость ветвей
- Размер корней

При размножении: **10% мутация**, при росте: **1% мутация**.

### Энергия
- **Свет** собирают листья (вверху сетки)
- **Питание** собирают корни (внизу сетки)
- Выше = больше света (конкуренция)
- Всё затухает экспоненциально (как в природе)

### Жизненный цикл
1. Собрать энергию (свет + питание)
2. Расти (вверх-листья, вниз-корни)
3. Размножиться (если достаточно энергии)
4. Постарей (шанс обрыва ветвей)
5. Умри (если энергия ≤ 0)

---

## ✅ Что включено

- ✅ Полная генетическая система с мутациями
- ✅ Физически точная система энергии
- ✅ Естественный отбор через конкуренцию
- ✅ Красивая Pygame визуализация
- ✅ Система статистики и анализа
- ✅ Сохранение генома популяции (JSON)
- ✅ Экспорт статистики (JSON/CSV)
- ✅ 49 юнит-тестов (все пройдены)
- ✅ Полная документация
- ✅ Кросс-платформенность (Win/Lin/Mac)

---

## 🧪 Запуск тестов

```bash
# Активировать окружение
source venv/bin/activate

# Запустить тесты
pytest tests/ -v

# С покрытием кода
pytest tests/ -v --cov=src

# Генерировать HTML отчёт
pytest tests/ --cov=src --cov-report=html
```

**Результат:** 49/49 тестов пройдены ✓

---

## 📊 Статистика проекта

| Метрика | Значение |
|---------|----------|
| Строк кода | 960 |
| Строк документации | 1300+ |
| Количество модулей | 8 |
| Количество классов | 10+ |
| Тестов | 49 |
| Покрытие кода | 55% |
| Зависимостей | 4 |
| Платформ поддержки | 3 |

---

## 🔧 Быстрые команды

```bash
# Просмотр всех команд
make help

# Установка
make install

# Запуск симуляции
make run

# Запуск тестов
make test

# Запуск тестов с покрытием
make test-cov

# Очистка
make clean
```

---

## 📁 Где найти что

| Что | Где |
|-----|-----|
| Исходный код | `src/` |
| Тесты | `tests/` |
| Сохранённые геномы | `data/saved_genomes/` |
| Документация | `*.md` файлы |
| Конфиг | `pyproject.toml`, `Makefile` |

---

## 🐛 Если что-то не работает

### "Module not found"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "No display" (Linux headless)
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

### Низкий FPS
Установите драйверы GPU:
```bash
sudo apt-get install mesa-utils nvidia-driver-*
```

**Больше помощи:** см. [README.md#troubleshooting](README.md#troubleshooting)

---

## 🎯 Следующие шаги

1. **Прямо сейчас:** Запустите `python src/main.py` и посмотрите как работает!

2. **Узнайте больше:** Прочитайте [README.md](README.md) или [ARCHITECTURE.md](ARCHITECTURE.md)

3. **Расширяйте:** Добавьте свои функции, отредактируйте параметры, создайте мутации!

4. **Анализируйте:** Смотрите на сохранённые геномы и статистику в `data/saved_genomes/`

---

## 💡 Примеры использования

### Изменить параметры симуляции
Отредактируйте `src/main.py`:
```python
app = TreeEvolutionApp(
    reproduction_mutation_rate=0.15,  # Увеличить мутацию
    initial_trees=10,                  # Больше деревьев
)
```

### Анализировать сохранённую популяцию
```python
from src.persistence import GenomeRepository
from src.genome import Genome

repo = GenomeRepository()
genomes = repo.load_population("data/saved_genomes/population_*.json")

for g in genomes:
    print(f"Height: {g.max_height:.1f}, Brittleness: {g.brittleness:.2f}")
```

### Запустить симуляцию без визуализации
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

---

## 📞 Дополнительная информация

- **Лицензия:** MIT (см. [LICENSE](LICENSE))
- **Python:** 3.8+
- **Зависимости:** pygame-ce, numpy, pytest
- **Статус:** ✅ Production Ready (ETAP 1)

---

## 🎉 Готовы начать?

```bash
# Копируйте и вставьте эту команду:
bash setup_env.sh && source venv/bin/activate && python src/main.py
```

**Наслаждайтесь симуляцией! 🌳**

---

**Версия:** 0.1.0  
**Дата:** 2026-12-12  
**Статус:** ✅ ETAP 1 Complete

👉 **Дальше:** Прочитайте [INDEX.md](INDEX.md) для полной навигации по проекту
