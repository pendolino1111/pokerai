#!/bin/bash
# PokerAI Setup Script for WSL 2
# Usage: bash setup.sh

set -e

echo "🎴 PokerAI Setup - WSL 2"
echo "========================"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
echo -e "${BLUE}[1/5]${NC} Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Install with: sudo apt install python3 python3-pip"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION found"

# Check CUDA
echo -e "${BLUE}[2/5]${NC} Checking CUDA..."
if ! command -v nvidia-smi &> /dev/null; then
    echo -e "${YELLOW}⚠ NVIDIA CUDA not found.${NC}"
    echo "Install CUDA toolkit with:"
    echo "  wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb"
    echo "  sudo dpkg -i cuda-keyring_1.1-1_all.deb"
    echo "  sudo apt update && sudo apt install cuda-toolkit-12-3 -y"
else
    nvidia-smi | grep "CUDA Capability"
    echo -e "${GREEN}✓${NC} CUDA available"
fi

# Create venv
echo -e "${BLUE}[3/5]${NC} Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} venv created"
else
    echo -e "${GREEN}✓${NC} venv already exists"
fi

# Activate venv and install dependencies
echo -e "${BLUE}[4/5]${NC} Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
echo -e "${GREEN}✓${NC} Dependencies installed"

# Verify PyTorch GPU
echo -e "${BLUE}[5/5]${NC} Verifying PyTorch + GPU..."
python3 << 'EOF'
import torch
print(f"PyTorch Version: {torch.__version__}")
print(f"CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"GPU Device: {torch.cuda.get_device_name(0)}")
    print(f"CUDA Version: {torch.version.cuda}")
else:
    print("⚠ CUDA not available - CPU mode")
EOF

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Open Windows PowerShell (admin) and start screenshot server:"
echo "   cd C:\\path\\to\\pokerai\\windows_capture"
echo "   python -m venv venv_windows"
echo "   .\\venv_windows\\Scripts\\activate"
echo "   pip install -r ..\\requirements_windows.txt"
echo "   python screenshot_server.py"
echo ""
echo "2. Then in WSL terminal:"
echo "   source venv/bin/activate"
echo "   python backend/main.py"
echo ""
echo "3. Open browser:"
echo "   http://localhost:8000"
echo ""
