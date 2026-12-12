# Быстрый старт на Linux Debian

## Предварительные требования

```bash
sudo apt-get update
sudo apt-get install python3 python3-venv python3-dev libsdl2-dev git
```

## Установка и запуск

### 1. Клонирование репозитория
```bash
git clone <repo-url>
cd tree-evolution-sim
```

### 2. Создание виртуального окружения
```bash
bash setup_env.sh
source venv/bin/activate
```

### 3. Запуск симуляции
```bash
python src/main.py
```

Окно откроется с симуляцией. Используйте:
- **SPACE** - Play/Pause
- **S** - Stop & Export (сохранит геномы и статистику)
- **Q** - Quit

## Запуск тестов

```bash
# Активировать окружение
source venv/bin/activate

# Запустить все тесты
pytest tests/ -v

# С покрытием кода
pytest tests/ -v --cov=src

# Генерировать HTML отчёт
pytest tests/ --cov=src --cov-report=html
# Откроется: htmlcov/index.html
```

## Возможные проблемы на Linux

### Ошибка: "pygame module not found"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Ошибка: "No display"
Если запускаете без графического интерфейса:
```bash
export SDL_VIDEODRIVER=dummy
python src/main.py
```

### Низкий FPS
Установите драйверы GPU:
```bash
sudo apt-get install mesa-utils nvidia-driver-* (для NVIDIA)
# или
sudo apt-get install amd-gpu-install (для AMD)
```

## Структура файлов сохранений

При нажатии **S** создаются файлы:

```
data/saved_genomes/
├── population_20261212_163000.json  # Геномы всех деревьев
└── stats_20261212_163000.json       # История статистики
```

### Формат population*.json:
```json
{
  "timestamp": "2026-12-12T16:30:00",
  "population_size": 25,
  "genomes": [
    {
      "max_height": 25.3,
      "branch_width": 3.1,
      "energy_cost_per_cell": 1.2,
      "yield_rate": 0.72,
      "temperature_preference": 20.5,
      "brittleness": 0.12,
      "root_size": 6.3
    }
  ],
  "metadata": {
    "steps": 10000,
    "initial_genomes": 5
  }
}
```

### Формат stats*.json:
```json
[
  {
    "step": 0,
    "population": 5,
    "avg_age": 0.0,
    "avg_height": 1.0,
    "diversity": 12.5
  },
  ...
]
```

## Параметры по умолчанию

Можно изменить в `src/main.py`:

```python
app = TreeEvolutionApp(
    grid_height=128,                    # Высота поля в клетках
    grid_width=128,                     # Ширина поля в клетках
    target_fps=60,                      # Целевой FPS
    reproduction_mutation_rate=0.1,     # 10% при размножении
    growth_mutation_rate=0.01,          # 1% при росте
    initial_trees=5,                    # Начальные деревья
)
```

## Использование на других хостах

Проект протестирован на:
- ✅ Linux Debian 11+
- ✅ Windows 10+
- ✅ macOS (требует Homebrew)

Принцип портативности:
1. Используются только кросс-платформенные библиотеки (pygame-ce, numpy)
2. Пути используют `pathlib.Path` (работают везде)
3. Скрипты установки для Windows и Linux/macOS

## Возврат в главное меню

Нажмите **Q** для выхода. Текущая симуляция будет остановлена.

Для сохранения нажимте **S** перед выходом.

---

**Примечание:** На первый запуск симуляция может быть медленной (рисует UI). После нескольких шагов FPS стабилизируется.
