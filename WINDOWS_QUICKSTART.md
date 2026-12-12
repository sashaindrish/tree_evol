# 🪟 Windows Quick Start Guide

**For Windows Users Only**

---

## ⚡ Fastest Way (Recommended)

**Double-click:**
```
run.bat
```

That's it! The simulation will start automatically.

---

## 📋 Step-by-Step Installation

### Step 1: Clone/Download Project
```
Already done - you have this folder
```

### Step 2: Initial Setup
Run this ONCE to create the virtual environment:

**Option A (Recommended):**
```cmd
run.bat
```

**Option B (Manual):**
1. Open Command Prompt
2. Navigate to project folder
3. Run: `setup_env.bat`
4. Wait for completion (1-2 minutes)

### Step 3: Run Simulation
Every time you want to run:

**Option A (Easiest):**
```cmd
run.bat
```

**Option B (After setup_env.bat was run once):**
```cmd
venv\Scripts\activate.bat
python src/main.py
```

**Option C (Direct, no activation needed):**
```cmd
venv\Scripts\python.exe src\main.py
```

---

## 🎮 Controls

```
SPACE  → Play / Pause
S      → Stop & Export (saves genomes and stats)
Q      → Quit
```

---

## 🧪 Run Tests

After setup, in Command Prompt:

```cmd
venv\Scripts\activate.bat
pytest tests/ -v
```

Or directly:
```cmd
venv\Scripts\python.exe -m pytest tests/ -v
```

---

## ⚙️ Troubleshooting

### "Module not found" error
**Solution:** Make sure venv is activated or use `venv\Scripts\python.exe`

```cmd
REM Option 1: Activate first
venv\Scripts\activate.bat
python src/main.py

REM Option 2: Direct
venv\Scripts\python.exe src/main.py
```

### "Python not found"
**Solution:** Install Python 3.8+ from https://www.python.org/

Then run from project folder:
```cmd
python --version
```
Should show 3.8 or higher.

### Low FPS
**Solution:** Ensure your graphics drivers are up to date

### "run.bat not working"
**Solution:** Try this instead:
```cmd
venv\Scripts\python.exe src/main.py
```

---

## 📊 Data Files

After running and pressing `S` (Stop & Export):

```
data/saved_genomes/
├── population_*.json  ← Genome data
└── stats_*.json       ← Statistics
```

These files can be analyzed in Excel or Python.

---

## 📚 Next Steps

1. **[README.md](README.md)** - Full documentation
2. **[ARCHITECTURE.md](ARCHITECTURE.md)** - How it works
3. **[RUN.md](RUN.md)** - Detailed run instructions

---

## ✅ Success Indicators

If you see:
- ✅ A window opens with a grid
- ✅ Colored squares appear (trees)
- ✅ FPS counter shows 30-60
- ✅ No error messages

**You're good to go!** 🎉

---

## 🔧 Advanced: Using PowerShell

If you prefer PowerShell:

```powershell
# Setup (once)
.\setup_env.bat

# Run
.\venv\Scripts\Activate.ps1
python src/main.py

# Or direct
.\venv\Scripts\python.exe src/main.py
```

---

## 📞 Still Having Issues?

1. Check you're in the right folder: `dir src/main.py` should show the file
2. Check Python is installed: `python --version` should show 3.8+
3. Try the direct method: `venv\Scripts\python.exe src/main.py`
4. Read [RUN.md](RUN.md) for more detailed instructions

---

**Version:** 0.1.0  
**Last Updated:** 2026-12-12  
**Status:** ✅ Ready to run
