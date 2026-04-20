# 🚀 GitHub Setup Guide - PokerAI

Projekt je připraven na GitHub! Tady jsou kroki:

---

## 1️⃣ Vytvoř nový GitHub Repository

**Na GitHub.com:**

1. Jdi na [github.com/new](https://github.com/new)
2. **Repository name:** `pokerai`
3. **Description:** `🎴 Real-time Pokémon card detection using YOLOv8 + GPU acceleration (RTX 5070)`
4. **Visibility:** Public (nebo Private)
5. **Initialize repo:** ❌ NE (už máme local repo)
6. Click **"Create repository"**

GitHub ti dá URL:
```
https://github.com/YOUR_USERNAME/pokerai.git
```

---

## 2️⃣ Push na GitHub

V terminále (~pokerai):

```bash
# Přidej remote
git remote add origin https://github.com/YOUR_USERNAME/pokerai.git

# Rename master branch na main (optional, but recommended)
git branch -M main

# Push
git push -u origin main
```

**Pokud máš SSH klíče:**
```bash
git remote add origin git@github.com:YOUR_USERNAME/pokerai.git
git branch -M main
git push -u origin main
```

---

## 3️⃣ Ověř na GitHub.com

Po push-u:
- 🌐 Otevřít `https://github.com/YOUR_USERNAME/pokerai`
- ✅ Měl bys vidět všechny soubory
- 📖 README.md se zobrazí v preview

---

## 📊 Co je v repo:

```
✅ 23 souborů
✅ ~2900 řádků kódu
✅ Kompletní dokumentace
✅ Setup skripty
✅ Tests
❌ Velké soubory ignorovány (models, venv, atd.)
```

---

## 🔄 Budoucí commity:

```bash
# Edit soubor
git add soubor.py
git commit -m "🎨 Popis změny"
git push
```

---

## 📝 Topics (Tagy pro GitHub)

Přidej na GitHub v **Repository Settings → Topics:**
- `pokemon`
- `yolo`
- `gpu`
- `object-detection`
- `card-detection`
- `rtx5070`
- `cuda`
- `deep-learning`

---

## ⭐ Doplň GitHub Profile

V `About` sekcí repo přidej:
- **Description:** Real-time Pokémon card detection
- **Website:** (pokud chceš)
- **Topics:** ↑ výše

---

## 🎯 Příští kroky:

1. ✅ Pushnout na GitHub
2. 🏷️ Přidat topics + description
3. ⭐ Optional: Create GitHub Pages (README)
4. 👥 Share s ostatními

---

## ❓ Potřebuješ pomoct?

Pokud máš issues:
```bash
# Check remote
git remote -v

# Check status
git status

# Show commits
git log

# Push again
git push -u origin main
```

---

**Hotovo! Máš GitHub repo připravený!** 🚀

Zkopíruj instukce výše a pushni! 📤
