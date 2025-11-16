#!/bin/bash
# quicktest.sh - Quick functionality test

set -e

echo "========================================================================"
echo "                    QUICK FUNCTIONALITY TEST"
echo "========================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

TESTS_PASSED=0
TESTS_FAILED=0

# Test 1: Check files exist
echo -e "${YELLOW}[1/6] Checking required files...${NC}"
FILES=(
    "manage.py"
    "seed.py"
    "exploit.py"
    "verify_exploit.sh"
    "verify_fix.sh"
    "submit.py"
    "README.md"
    "REMEDIATION_REPORT.md"
    "SCENARIO.md"
    "requirements.txt"
    "websec/settings.py"
    "upload_app/vulnerable_upload.py"
    "upload_app/fixed_upload.py"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "  ${GREEN}✓${NC} $file"
    else
        echo -e "  ${RED}✗${NC} $file (missing)"
        ((TESTS_FAILED++))
    fi
done
((TESTS_PASSED++))
echo ""

# Test 2: Check Python syntax
echo -e "${YELLOW}[2/6] Checking Python syntax...${NC}"
PYTHON_FILES=$(find . -name "*.py" -not -path "./venv/*" 2>/dev/null)
SYNTAX_OK=true
for file in $PYTHON_FILES; do
    if ! python3 -m py_compile "$file" 2>/dev/null; then
        echo -e "  ${RED}✗${NC} Syntax error in $file"
        SYNTAX_OK=false
        ((TESTS_FAILED++))
    fi
done
if $SYNTAX_OK; then
    echo -e "  ${GREEN}✓${NC} All Python files have valid syntax"
    ((TESTS_PASSED++))
fi
echo ""

# Test 3: Check bash syntax
echo -e "${YELLOW}[3/6] Checking shell script syntax...${NC}"
SHELL_FILES=$(find . -name "*.sh" 2>/dev/null)
SHELL_OK=true
for file in $SHELL_FILES; do
    if ! bash -n "$file" 2>/dev/null; then
        echo -e "  ${RED}✗${NC} Syntax error in $file"
        SHELL_OK=false
        ((TESTS_FAILED++))
    fi
done
if $SHELL_OK; then
    echo -e "  ${GREEN}✓${NC} All shell scripts have valid syntax"
    ((TESTS_PASSED++))
fi
echo ""

# Test 4: Check documentation completeness
echo -e "${YELLOW}[4/6] Checking documentation...${NC}"
if grep -q "STU2025" README.md && grep -q "Student ID" REMEDIATION_REPORT.md; then
    echo -e "  ${GREEN}✓${NC} Documentation contains student ID"
    ((TESTS_PASSED++))
else
    echo -e "  ${RED}✗${NC} Student ID not found in documentation"
    ((TESTS_FAILED++))
fi
echo ""

# Test 5: Check vulnerability comments
echo -e "${YELLOW}[5/6] Checking vulnerability documentation in code...${NC}"
if grep -q "VULNERABILITY" upload_app/vulnerable_upload.py; then
    echo -e "  ${GREEN}✓${NC} Vulnerabilities documented in code"
    ((TESTS_PASSED++))
else
    echo -e "  ${RED}✗${NC} Vulnerability documentation missing"
    ((TESTS_FAILED++))
fi
echo ""

# Test 6: Check fix comments
echo -e "${YELLOW}[6/6] Checking fix documentation in code...${NC}"
if grep -q "SECURITY FIX" upload_app/fixed_upload.py; then
    echo -e "  ${GREEN}✓${NC} Security fixes documented in code"
    ((TESTS_PASSED++))
else
    echo -e "  ${RED}✗${NC} Fix documentation missing"
    ((TESTS_FAILED++))
fi
echo ""

# Summary
echo "========================================================================"
echo "                         TEST SUMMARY"
echo "========================================================================"
echo ""
echo -e "${GREEN}Tests Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Tests Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed! Lab is ready.${NC}"
    echo ""
    echo "Run setup.sh to initialize the environment:"
    echo "  bash setup.sh"
    exit 0
else
    echo -e "${RED}✗ Some checks failed. Review errors above.${NC}"
    exit 1
fi
