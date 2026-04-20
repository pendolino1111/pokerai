# 🚀 QUICK START - PokerAI

Spuštění během **5 minut**.

## 📋 Předpoklady

- ✅ Windows 11 Pro/Enterprise
- ✅ WSL 2 s Ubuntu
- ✅ NVIDIA GPU (RTX 5070)
- ✅ Python 3.9+

---

## ⚡ 5 Minute Setup

### Step 1️⃣ - WSL CUDA Setup (jednou)

V WSL terminal:
```bash
# Check CUDA
nvidia-smi

# Pokud NOT found:
wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt update
sudo apt install cuda-toolkit-12-3 -y
```

### Step 2️⃣ - WSL Backend Setup

```bash
cd ~/pokerai

# Setup venv
bash setup.sh

# Activate
source venv/bin/activate

# Run backend
python backend/main.py
```

✅ Backend běží na http://localhost:8000

### Step 3️⃣ - Windows Screenshot Server

V **nové** PowerShell (admin):
```powershell
cd C:\path\to\pokerai\windows_capture

# One-time setup
.\setup.cmd

# Start server
.\start_server.cmd
```

✅ Screenshot server běží na http://localhost:9000

### Step 4️⃣ - Browser

Otevři: **http://localhost:8000**

🎉 **Hotovo!** Ukaž kamerě pokémon karty!

---

## 🔧 Troubleshooting

| Problém | Řešení |
|---------|--------|
| Screenshot fails | Ověř `curl http://localhost:9000/health` |
| Slow FPS | Sniž `RESIZE_SCALE` v `backend/config.py` |
| No detections | Zvětši předmět na obrazovce |
| CUDA error | Spusť `nvidia-smi` a ověř instalaci |

---

## 📊 Performance

**RTX 5070:**
- 🟢 yolov8n.pt + RESIZE_SCALE=0.8 = **30+ fps**
- 🟡 yolov8s.pt + RESIZE_SCALE=0.8 = **20-25 fps**
- 🔴 Bez GPU = **2-3 fps** ❌

---

## 📁 Files You'll Edit

1. **Config:** `backend/config.py`
   ```python
   YOLO_MODEL = "yolov8s.pt"  # Change this
   FPS_LIMIT = 30  # Or this
   ```

2. **Models:** 
   - First run auto-downloads `yolov8n.pt` (~6MB)
   - Switch to `yolov8s.pt` (~22MB) for better accuracy

---

## 🎯 Next Steps After Setup

✅ **Detekce funguje?** Super!

Teď můžeš:
- 📊 Ajustovat modely v `backend/config.py`
- 🎨 Upravit frontend v `frontend/index.html`
- 💾 Nahrávat detekce do DB
- 🤖 Přidat Ollama pro AI popis

---

## 📞 Help

- Backend logs: Terminal kde běží `python backend/main.py`
- Screenshot server logs: Terminal kde běží `start_server.cmd`
- Browser console: F12 v browseru

---

**Made with ❤️ for RTX 5070 users**
