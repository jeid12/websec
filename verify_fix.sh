#!/bin/bash
# verify_fix.sh - Verifies that secure endpoint blocks exploit attempts

set -e

echo "========================================================================"
echo "                SECURITY FIX VERIFICATION SCRIPT"
echo "                Testing Secure Endpoint"
echo "========================================================================"
echo ""

BASE_URL="http://localhost:8000"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASS_COUNT=0
FAIL_COUNT=0

# Check if server is running
echo -e "${YELLOW}[*] Checking if server is running...${NC}"
if ! curl -s -o /dev/null -w "%{http_code}" "$BASE_URL" | grep -q "200"; then
    echo -e "${RED}[!] Server is not running on $BASE_URL${NC}"
    exit 1
fi
echo -e "${GREEN}[✓] Server is running${NC}"
echo ""

# Test 1: Extension Validation
echo -e "${YELLOW}[*] Test 1: Attempting to upload PHP file (should be blocked)${NC}"
echo "<?php system(\$_GET['cmd']); ?>" > /tmp/shell.php
RESPONSE=$(curl -s -X POST "$BASE_URL/api/upload/secure" \
    -F "file=@/tmp/shell.php" \
    -F "username=testuser")

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: PHP file blocked${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: PHP file was accepted${NC}"
    ((FAIL_COUNT++))
fi
rm -f /tmp/shell.php
echo ""

# Test 2: Magic Byte Validation
echo -e "${YELLOW}[*] Test 2: Uploading text file with .jpg extension (should be blocked)${NC}"
echo "This is not an image" > /tmp/fake.jpg
RESPONSE=$(curl -s -X POST "$BASE_URL/api/upload/secure" \
    -F "file=@/tmp/fake.jpg" \
    -F "username=testuser")

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: Fake image blocked by magic byte validation${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: Fake image was accepted${NC}"
    ((FAIL_COUNT++))
fi
rm -f /tmp/fake.jpg
echo ""

# Test 3: File Size Limit
echo -e "${YELLOW}[*] Test 3: Uploading oversized file (should be blocked)${NC}"
# Create a 6MB file (limit is 5MB)
dd if=/dev/zero of=/tmp/large.jpg bs=1M count=6 2>/dev/null
RESPONSE=$(curl -s -X POST "$BASE_URL/api/upload/secure" \
    -F "file=@/tmp/large.jpg" \
    -F "username=testuser")

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: Oversized file blocked${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: Oversized file was accepted${NC}"
    ((FAIL_COUNT++))
fi
rm -f /tmp/large.jpg
echo ""

# Test 4: Path Traversal Prevention
echo -e "${YELLOW}[*] Test 4: Attempting path traversal (should be blocked)${NC}"
# Create a valid small image
convert -size 100x100 xc:blue /tmp/test.png 2>/dev/null || {
    # Fallback if ImageMagick not available
    echo -e "${YELLOW}[!] ImageMagick not found, skipping image tests${NC}"
    echo "Will test with PNG header instead"
    printf "\x89\x50\x4E\x47\x0D\x0A\x1A\x0A" > /tmp/test.png
}

RESPONSE=$(curl -s -X POST "$BASE_URL/api/upload/secure" \
    -F "file=@/tmp/test.png;filename=../../../tmp/pwned.png" \
    -F "username=testuser")

# Check if file was renamed (secure endpoint should use random name)
if echo "$RESPONSE" | grep -q "success"; then
    # Check if filename in response is randomized (UUID format)
    FILE_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('file_id', ''))" 2>/dev/null || echo "")
    if [[ "$FILE_ID" =~ ^[a-f0-9]{32}\. ]]; then
        echo -e "${GREEN}[✓] PASS: Filename randomized, path traversal prevented${NC}"
        ((PASS_COUNT++))
    else
        echo -e "${RED}[✗] FAIL: Filename not properly randomized${NC}"
        ((FAIL_COUNT++))
    fi
else
    echo -e "${GREEN}[✓] PASS: Upload blocked${NC}"
    ((PASS_COUNT++))
fi
rm -f /tmp/test.png
echo ""

# Test 5: SSRF - File Protocol Blocked
echo -e "${YELLOW}[*] Test 5: Attempting SSRF with file:// protocol (should be blocked)${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/import/secure" \
    -H "Content-Type: application/json" \
    -d '{"url": "file:///etc/passwd", "username": "attacker"}')

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: file:// protocol blocked${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: file:// protocol was accepted${NC}"
    ((FAIL_COUNT++))
fi
echo ""

# Test 6: SSRF - HTTP Protocol Requirement
echo -e "${YELLOW}[*] Test 6: Attempting SSRF with http:// (should be blocked, only https allowed)${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/import/secure" \
    -H "Content-Type: application/json" \
    -d '{"url": "http://example.com/image.jpg", "username": "attacker"}')

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: Non-HTTPS URL blocked${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: Non-HTTPS URL was accepted${NC}"
    ((FAIL_COUNT++))
fi
echo ""

# Test 7: SSRF - Private IP Blocked
echo -e "${YELLOW}[*] Test 7: Attempting SSRF to localhost (should be blocked)${NC}"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/import/secure" \
    -H "Content-Type: application/json" \
    -d '{"url": "https://127.0.0.1:8000/api/debug", "username": "attacker"}')

if echo "$RESPONSE" | grep -q "error"; then
    echo -e "${GREEN}[✓] PASS: Private IP address blocked${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: Private IP address was accepted${NC}"
    ((FAIL_COUNT++))
fi
echo ""

# Test 8: Valid Image Upload (Should succeed)
echo -e "${YELLOW}[*] Test 8: Uploading valid image (should succeed)${NC}"
# Create a small valid PNG
printf "\x89\x50\x4E\x47\x0D\x0A\x1A\x0A\x00\x00\x00\x0DIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xDE" > /tmp/valid.png
printf "\x00\x00\x00\x0CIDAT\x08\x99c\xF8\x0F\x00\x00\x01\x01\x00\x05\x18\x0Dd\xFE" >> /tmp/valid.png
printf "\x00\x00\x00\x00IEND\xAEB\x60\x82" >> /tmp/valid.png

RESPONSE=$(curl -s -X POST "$BASE_URL/api/upload/secure" \
    -F "file=@/tmp/valid.png" \
    -F "username=testuser")

if echo "$RESPONSE" | grep -q "success"; then
    echo -e "${GREEN}[✓] PASS: Valid image accepted${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((PASS_COUNT++))
else
    echo -e "${RED}[✗] FAIL: Valid image rejected${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    ((FAIL_COUNT++))
fi
rm -f /tmp/valid.png
echo ""

# Summary
echo "========================================================================"
echo -e "                    ${GREEN}VERIFICATION SUMMARY${NC}"
echo "========================================================================"
echo ""
echo -e "${GREEN}Tests Passed: $PASS_COUNT${NC}"
echo -e "${RED}Tests Failed: $FAIL_COUNT${NC}"
echo ""

if [ $FAIL_COUNT -eq 0 ]; then
    echo -e "${GREEN}✓ ALL TESTS PASSED${NC}"
    echo "The secure endpoint successfully blocks all exploit attempts!"
    echo ""
    echo "Security controls verified:"
    echo "  ✓ Extension whitelist enforcement"
    echo "  ✓ Magic byte validation"
    echo "  ✓ File size limits"
    echo "  ✓ Filename sanitization & randomization"
    echo "  ✓ Path traversal prevention"
    echo "  ✓ SSRF mitigation (file:// blocked)"
    echo "  ✓ SSRF mitigation (private IPs blocked)"
    echo "  ✓ Protocol restriction (HTTPS only)"
    echo ""
    exit 0
else
    echo -e "${RED}✗ SOME TESTS FAILED${NC}"
    echo "Review the secure endpoint implementation"
    exit 1
fi
