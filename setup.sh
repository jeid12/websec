#!/bin/bash
# setup.sh - Complete lab setup script

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "========================================================================"
echo "           FILE UPLOAD VULNERABILITY LAB - SETUP"
echo "========================================================================"
echo -e "${NC}"

# Check Python version
echo -e "${YELLOW}[*] Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[!] Python 3 is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}[✓] Python $PYTHON_VERSION found${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}[*] Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}[✓] Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}[*] Activating virtual environment...${NC}"
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}[*] Installing dependencies...${NC}"
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}[✓] Dependencies installed${NC}"

# Run migrations
echo -e "${YELLOW}[*] Running database migrations...${NC}"
python manage.py makemigrations upload_app --noinput 2>/dev/null || true
python manage.py migrate --noinput
echo -e "${GREEN}[✓] Database migrated${NC}"

# Seed database
echo -e "${YELLOW}[*] Seeding database and creating flag...${NC}"
python seed.py
echo -e "${GREEN}[✓] Database seeded${NC}"

# Create directories
echo -e "${YELLOW}[*] Creating required directories...${NC}"
mkdir -p uploads secure_uploads data evidence static
echo -e "${GREEN}[✓] Directories created${NC}"

# Make scripts executable
echo -e "${YELLOW}[*] Making scripts executable...${NC}"
chmod +x verify_exploit.sh verify_fix.sh exploit.py submit.py seed.py
echo -e "${GREEN}[✓] Scripts configured${NC}"

echo ""
echo -e "${BLUE}========================================================================"
echo "                    SETUP COMPLETE!"
echo "========================================================================${NC}"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo ""
echo -e "1. Start the server:"
echo -e "   ${YELLOW}python manage.py runserver${NC}"
echo ""
echo -e "2. Access the application:"
echo -e "   ${YELLOW}http://localhost:8000${NC}"
echo ""
echo -e "3. Run exploit demonstration:"
echo -e "   ${YELLOW}python exploit.py${NC}"
echo ""
echo -e "4. Verify exploits work:"
echo -e "   ${YELLOW}./verify_exploit.sh${NC}"
echo ""
echo -e "5. Verify fixes work:"
echo -e "   ${YELLOW}./verify_fix.sh${NC}"
echo ""
echo -e "6. Create submission package:"
echo -e "   ${YELLOW}python submit.py your.email@example.com${NC}"
echo ""
echo -e "${BLUE}========================================================================${NC}"
echo ""
