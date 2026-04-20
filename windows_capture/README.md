# 📸 PokerAI Screenshot Server (Windows)

Jednoduché HTTP API pro capture desktopového screenshotu - běží na Windows, posílá data do WSL.

## ⚡ Quick Start

### Option 1: Automated Setup
```bash
setup.cmd
start_server.cmd
```

### Option 2: Manual Setup

1. **Create venv:**
```powershell
python -m venv venv_windows
.\venv_windows\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r ..\requirements_windows.txt
```

3. **Run server:**
```bash
python screenshot_server.py
```

Server bude dostupný na: **http://localhost:9000**

## 🔌 API Endpoints

### GET /screenshot
Vrací PNG obrázek aktuálního screenshotu
```bash
curl http://localhost:9000/screenshot -o screenshot.png
```

### GET /health
Health check
```bash
curl http://localhost:9000/health
```

## 🔧 Configuration

Edituj `screenshot_server.py`:
```python
# Port (default: 9000)
port=9000

# Format (PNG, JPEG)
format="PNG"  # PNG má lepší kvalitu
```

## 📡 From WSL

V WSL backend se přistupuje takto:
```python
response = requests.get("http://localhost:9000/screenshot", timeout=2)
```

Nebo pokud máš speciální setup:
```python
response = requests.get("http://host.docker.internal:9000/screenshot")
```

## 🐛 Troubleshooting

### Port 9000 already in use
```powershell
netstat -ano | findstr :9000
taskkill /PID [PID] /F
```

### Firewall blocking
Windows Defender Firewall → Allow app through firewall → Python

## 📊 Performance

- Snímky jsou optimalizované pro transfer
- PNG formát zachová kvalitu
- Lokálně: ~5-10ms per screenshot

## 🔐 Security Note

Server je dostupný z lokální sítě! Pokud jej spouštíš na veřejné IP, přidej authentication.

---

**Potřebuješ pomoct?** Viz hlavní [README.md](../README.md)
