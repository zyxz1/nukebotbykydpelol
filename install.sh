#!/bin/bash

###########################################
#  Discord RAT - Termux Installer
#  Run: chmod +x install.sh && ./install.sh
###########################################

echo "=========================================="
echo "   Discord RAT - Termux Installer"
echo "=========================================="
echo ""

# Update packages
echo "[*] Updating packages..."
pkg update -y && pkg upgrade -y

# Install Python and dependencies
echo "[*] Installing Python..."
pkg install python python-pip -y

# Install required packages for features
echo "[*] Installing system packages..."
pkg install git openssh nmap wget curl termux-api -y

# Install Termux API (for Android features)
echo "[*] Setting up Termux API..."
pkg install termux-api -y

# Install Python dependencies
echo "[*] Installing Python packages..."
pip install --upgrade pip

# Install core packages
pip install discord.py requests aiohttp psutil Pillow pynput

# Try to install optional packages (may fail on some devices)
echo "[*] Installing optional packages..."
pip install opencv-python 2>/dev/null || echo "[!] OpenCV not available"
pip install cryptography 2>/dev/null || echo "[!] Cryptography not available"

# Set permissions
echo "[*] Setting permissions..."
chmod +x bot.py

# Create run script
echo "[*] Creating run script..."
cat > run.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
python bot.py
EOF
chmod +x run.sh

echo ""
echo "=========================================="
echo "   Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Edit config.py with your Discord credentials"
echo "  2. Run: python bot.py"
echo ""
echo "Or use: ./run.sh"
echo ""

# Grant Termux API permissions
echo "[*] Requesting Termux API permissions..."
termux-setup-storage 2>/dev/null