# 🎴 PokerAI - Real-time Card Detection with GPU

Detekce a analýza pokémon karet v reálném čase pomocí YOLO v8 + GPU akcelerace v WSL 2.

**Stack:**
- 🖥️ **Frontend:** HTML5 Canvas + WebSocket
- 🐍 **Backend:** FastAPI + YOLO v8 + EasyOCR (WSL 2 + CUDA)
- 📷 **Source:** Windows Desktop Screenshot
- 🚀 **GPU:** RTX 5070 (NVIDIA CUDA)

---

## 📋 Požadavky

- **Windows 11 Pro/Enterprise** (WSL 2 support)
- **NVIDIA GPU** s CUDA supportem (RTX 5070 ✓)
- **WSL 2** nainstalován
- **Python 3.9+** v WSL

---

## ⚡ Setup (Krok za krokem)

### 1️⃣ WSL 2 + CUDA Setup

#### Na Windows PowerShell (admin):

```powershell
# Ověř WSL 2
wsl --list -v

# Pokud potřebuješ WSL 2:
wsl --install
wsl --set-default-version 2
```

#### V WSL 2 (Ubuntu):

```bash
# Update
sudo apt update && sudo apt upgrade -y

# NVIDIA CUDA toolkit (v WSL)
wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt update
sudo apt install cuda-toolkit-12-3 -y

# Ověř CUDA
nvcc --version
nvidia-smi

# cuDNN (optional ale doporučeno)
sudo apt install libcudnn9-dev -y
```

### 2️⃣ Backend Setup (WSL)

```bash
cd ~/pokerai

# Python venv
python3 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt

# Ověř PyTorch + CUDA
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}')"
```

### 3️⃣ Windows Screenshot Server Setup

```powershell
# Na Windows CMD/PowerShell

cd C:\path\to\pokerai\windows_capture

# Python venv (Windows)
python -m venv venv_windows
.\venv_windows\Scripts\activate

# Dependencies
pip install -r ..\requirements_windows.txt
```

### 4️⃣ Spuštění

#### Terminal 1 - Windows Screenshot Server:
```powershell
cd C:\path\to\pokerai\windows_capture
.\venv_windows\Scripts\activate
python screenshot_server.py

# Server běží na http://localhost:9000
```

#### Terminal 2 - WSL Backend:
```bash
cd ~/pokerai
source venv/bin/activate
python backend/main.py

# Backend běží na http://localhost:8000
```

#### Browser:
```
http://localhost:8000/
```

---

## 🔧 Konfigurace

Edituj `backend/config.py`:

```python
# YOLO model size
YOLO_MODEL = "yolov8n.pt"  # nano (fastest)
# YOLO_MODEL = "yolov8s.pt"  # small (better accuracy)

# Detection confidence
CONFIDENCE_THRESHOLD = 0.5

# Processing speed
FPS_LIMIT = 30
RESIZE_SCALE = 0.8  # 0-1 (menší = rychlejší)

# OCR
USE_OCR = True
```

---

## 📊 Performance Tips

| Setting | Speed ↑ | Accuracy ↓ |
|---------|---------|-----------|
| `yolov8n.pt` | ✅ Fastest | ⚠️ Lower |
| `yolov8s.pt` | 🟡 Medium | ✅ Better |
| `RESIZE_SCALE = 0.6` | ✅ 40% faster | ⚠️ Less detail |
| `FPS_LIMIT = 15` | ✅ Lower CPU | - |
| `USE_OCR = False` | ✅ 2x faster | No text |

**Pro RTX 5070:** Doporučuji `yolov8s.pt` + `RESIZE_SCALE=0.8` + `FPS_LIMIT=30`

---

## 🐛 Troubleshooting

### ❌ "Screenshot server connection refused"
```bash
# Ověř Windows server
curl http://localhost:9000/health

# Firewall? Otevři port 9000
```

### ❌ "CUDA not found" v WSL
```bash
# Ověř CUDA toolkit
nvcc --version
nvidia-smi

# Reinstall if needed
sudo apt remove cuda-toolkit-*
sudo apt install cuda-toolkit-12-3 -y
```

### ❌ "ModuleNotFoundError: No module named 'ultralytics'"
```bash
# Reinstall requirements
pip install --upgrade -r requirements.txt

# nebo konkrétně
pip install ultralytics==8.0.228
```

### ❌ "Slow FPS / High latency"
- Snížit `RESIZE_SCALE` na 0.6
- Snížit `FPS_LIMIT` na 15
- Použít `yolov8n.pt` místo `yolov8s.pt`
- Vypnout `USE_OCR`

---

## 📁 Project Structure

```
pokerai/
├── backend/
│   ├── main.py           # FastAPI + YOLO + WebSocket
│   └── config.py         # Konfigurace
├── frontend/
│   └── index.html        # Browser UI
├── windows_capture/
│   └── screenshot_server.py  # Windows HTTP server
├── requirements.txt      # WSL dependencies
├── requirements_windows.txt  # Windows dependencies
└── README.md
```

---

## 🚀 Advanced Usage

### Docker Support (Coming Soon)
```bash
docker compose up
```

### Remote Access (Ngrok)
```bash
ngrok http 8000
# Browser: https://xxxx-xx-xxxx-xxxx.ngrok.io
```

### Recording
Frontend má tlačítko `📸 Capture` na stažení screenshotu

### Logging
```python
DEBUG = True  # v config.py
```

---

## 📈 Monitoring

Health check:
```bash
curl http://localhost:8000/health
```

Stats:
```bash
curl http://localhost:8000/stats
```

---

## 🎯 Next Steps

1. ✅ Setup WSL + CUDA
2. ✅ Spusť Windows screenshot server
3. ✅ Spusť WSL backend
4. ✅ Otevři browser na http://localhost:8000
5. 🎴 Ukaž kamerě pokémon karty!

---

## 📝 Notes

- Detekce pracuje na GPU (CUDA) - bez ní by to bylo 10x pomalejší
- OCR čísel je optional - dá se vypnout pro lepší FPS
- Resolution detekce je limitovaná velikostí vstupního obrázku
- Krabičky se kreslí v reálném čase bez latence

---

## 🤝 Contributing

Feedback? Issues? PRs welcome!

---

**Made with ❤️ for Pokémon collectors using RTX 5070**
