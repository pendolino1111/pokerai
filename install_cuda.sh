#!/bin/bash
# PokerAI Complete Installer for WSL 2
# This script installs CUDA, Python deps, and sets up the project

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔════════════════════════════════════╗"
echo "║   PokerAI - WSL 2 CUDA Setup       ║"
echo "║   RTX 5070 GPU Acceleration        ║"
echo "╚════════════════════════════════════╝"
echo -e "${NC}"

# Step 1: Update system
echo -e "\n${BLUE}[1/7]${NC} Updating system..."
sudo apt update && sudo apt upgrade -y > /dev/null
echo -e "${GREEN}✓${NC} System updated"

# Step 2: Check CUDA
echo -e "\n${BLUE}[2/7]${NC} Checking CUDA installation..."
if command -v nvidia-smi &> /dev/null; then
    echo -e "${GREEN}✓${NC} CUDA already installed"
    nvidia-smi | head -3
else
    echo -e "${YELLOW}⚠${NC} CUDA not found. Installing..."
    
    wget https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb 2>/dev/null
    sudo dpkg -i cuda-keyring_1.1-1_all.deb
    sudo apt update > /dev/null
    
    echo "Installing CUDA toolkit (this may take a few minutes)..."
    sudo apt install cuda-toolkit-12-3 -y > /dev/null
    
    rm cuda-keyring_1.1-1_all.deb
    
    # Add to PATH
    echo 'export PATH=/usr/local/cuda/bin:$PATH' >> ~/.bashrc
    echo 'export LD_LIBRARY_PATH=/usr/local/cuda/lib64:$LD_LIBRARY_PATH' >> ~/.bashrc
    source ~/.bashrc
    
    echo -e "${GREEN}✓${NC} CUDA installed"
    nvcc --version
fi

# Step 3: Install Python essentials
echo -e "\n${BLUE}[3/7]${NC} Installing Python essentials..."
sudo apt install -y python3.11 python3-pip python3.11-venv > /dev/null
echo -e "${GREEN}✓${NC} Python installed"
python3 --version

# Step 4: Install system dependencies for OpenCV
echo -e "\n${BLUE}[4/7]${NC} Installing OpenCV dependencies..."
sudo apt install -y \
    libopencv-dev \
    python3-opencv \
    libatlas-base-dev \
    libjasper-dev \
    libtiff5-dev \
    libjasper-dev \
    libhdf5-dev \
    libharfbuzz0b \
    libwebp6 > /dev/null
echo -e "${GREEN}✓${NC} Dependencies installed"

# Step 5: Create virtual environment
echo -e "\n${BLUE}[5/7]${NC} Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3.11 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip setuptools wheel > /dev/null
    echo -e "${GREEN}✓${NC} venv created"
else
    source venv/bin/activate
    echo -e "${GREEN}✓${NC} venv already exists"
fi

# Step 6: Install Python packages
echo -e "\n${BLUE}[6/7]${NC} Installing Python packages (this may take a few minutes)..."
echo "  - FastAPI/Uvicorn"
echo "  - YOLOv8"
echo "  - EasyOCR"
echo "  - PyTorch with CUDA support"

pip install -r requirements.txt > /dev/null 2>&1 || {
    echo -e "${YELLOW}⚠${NC} Some packages failed, retrying individually..."
    pip install fastapi uvicorn opencv-python Pillow numpy requests
    pip install ultralytics
    pip install easyocr
}

echo -e "${GREEN}✓${NC} Packages installed"

# Step 7: Verify GPU
echo -e "\n${BLUE}[7/7]${NC} Verifying GPU setup..."
python3 << 'EOF'
import sys
try:
    import torch
    print(f"✓ PyTorch: {torch.__version__}")
    print(f"✓ CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"✓ GPU: {torch.cuda.get_device_name(0)}")
        print(f"✓ CUDA Version: {torch.version.cuda}")
    else:
        print("⚠ GPU not available - will run in CPU mode (slower)")
    sys.exit(0)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)
EOF

GPU_CHECK=$?

echo ""
if [ $GPU_CHECK -eq 0 ]; then
    echo -e "${GREEN}╔════════════════════════════════════╗"
    echo "║     ✅ Setup Complete!             ║"
    echo "╚════════════════════════════════════╝${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Activate venv:"
    echo -e "   ${BLUE}source venv/bin/activate${NC}"
    echo ""
    echo "2. Start Windows screenshot server:"
    echo -e "   ${BLUE}cd windows_capture && python screenshot_server.py${NC}"
    echo ""
    echo "3. Start backend (in new terminal):"
    echo -e "   ${BLUE}source venv/bin/activate && python backend/main.py${NC}"
    echo ""
    echo "4. Open browser:"
    echo -e "   ${BLUE}http://localhost:8000${NC}"
    echo ""
else
    echo -e "${RED}✗ Setup failed${NC}"
    echo "Check error messages above"
    exit 1
fi
