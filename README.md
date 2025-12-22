# File Upload Vulnerability Lab - SecureShare

## 📋 Project Overview

**Student ID:** 222001967  
**Lab Type:** File Upload Security Testing  
**Technology Stack:** Python + Django  
**Difficulty:** Intermediate

This lab demonstrates common file upload vulnerabilities and their remediation in a web application. It includes both vulnerable and secure implementations to practice exploitation and defense.

## 🎯 Learning Objectives

- Understand file upload attack vectors
- Practice exploitation techniques (path traversal, SSRF, arbitrary file upload)
- Learn secure file handling practices
- Implement defense-in-depth security controls

## 📦 Deliverables

- ✅ Vulnerable upload endpoint (`vulnerable_upload.py`)
- ✅ Secure upload endpoint (`fixed_upload.py`)
- ✅ Seed script with unique per-instance flag (`seed.py`)
- ✅ Exploit demonstration script (`exploit.py`)
- ✅ Automated verification scripts (`verify_exploit.sh`, `verify_fix.sh`)
- ✅ Comprehensive remediation report (`REMEDIATION_REPORT.md`)
- ✅ Email submission utility (`submit.py`)

## 🚀 Quick Start

### Prerequisites

```bash
# Required
- Python 3.8+
- pip (Python package manager)
- curl (for verification scripts)

# Optional
- ImageMagick (for advanced image testing)
```

### Installation

```bash
# 1. Navigate to project directory
cd /home/jeid/Desktop/projects/websec

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run database migrations
python manage.py migrate

# 4. Seed the database and create flag
python seed.py
```

**Note:** The seed script will output your unique flag. **Save this flag** - it's your capture target!

### Running the Application

```bash
# Start Django development server
python manage.py runserver

# Server will be available at:
# http://localhost:8000
```

Access points:
- **Main Page:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin (username: `admin`, password: `admin123`)
- **Vulnerable Upload:** POST to `/api/upload/vulnerable`
- **Secure Upload:** POST to `/api/upload/secure`

## 🔍 Lab Components

### 1. Technology Stack & Rationale

**Language:** Python 3  
**Framework:** Django 4.2

**Why Django?**
- **Rapid Development:** Built-in ORM, admin panel, and form handling
- **Security Features:** CSRF protection, SQL injection prevention (when configured properly)
- **Realistic:** Widely used in production environments
- **Educational:** Clear separation of concerns makes vulnerabilities easier to understand
- **Python Ecosystem:** Rich libraries for image processing (Pillow), magic byte detection (python-magic)

### 2. Scenario & Threat Model

**Feature:** Avatar Upload System  
SecureShare is a professional networking platform where users can upload profile avatars. The upload functionality is used to personalize user profiles.

**Attacker Profile:**
- **Who:** External unauthenticated attacker
- **Access:** Internet-facing upload endpoint
- **Goal:** 
  1. Read sensitive files (flag) from server filesystem
  2. Execute arbitrary code on server
  3. Gain access to internal network services
  4. Exfiltrate database contents

**Attack Surface:**
- File upload endpoint (POST `/api/upload/vulnerable`)
- URL import endpoint (POST `/api/import/vulnerable`)
- Debug information endpoint (GET `/api/debug`)
- Uploaded files directory (`/uploads/`)

**Trust Boundary:** Application trusts user-provided:
- Filenames
- Content-Type headers
- File content
- URL inputs

### 3. Per-Instance Flag

**Format:** `FLAG-STU2025-{16_RANDOM_CHARS}`

**Storage Locations:**
1. **File System:** `/home/jeid/Desktop/projects/websec/data/secret.flag`
2. **Database:** `AdminSecret` table, key=`master_flag`

**Exploit Target:** Use SSRF or path traversal to read the flag file.

## 🐛 Vulnerabilities Implemented

### Vulnerability 1: No File Extension Validation
**Location:** `vulnerable_upload.py:50-52`  
**Issue:** Accepts any file type (`.php`, `.py`, `.jsp`, `.asp`, etc.)  
**Impact:** Arbitrary file upload, potential code execution

### Vulnerability 2: Unsanitized Filename (Path Traversal)
**Location:** `vulnerable_upload.py:54-66`  
**Issue:** Uses original filename without sanitization  
**Exploitation:** Upload with filename `../../../etc/passwd`  
**Impact:** Write files to arbitrary locations

### Vulnerability 3: Only Checks Content-Type Header
**Location:** `vulnerable_upload.py:58-61`  
**Issue:** Content-Type is client-controlled and easily spoofed  
**Exploitation:** Upload `.php` with Content-Type: `image/jpeg`  
**Impact:** Bypass weak validation

### Vulnerability 4: No File Size Limits
**Location:** `vulnerable_upload.py:63`  
**Issue:** No maximum file size enforcement  
**Impact:** Denial of Service through storage exhaustion

### Vulnerability 5: Files Stored in Webroot
**Location:** `vulnerable_upload.py:64-66`  
**Issue:** Uploads accessible via direct URL  
**Impact:** Uploaded scripts can be executed by web server

### Vulnerability 6: No Magic Byte Validation
**Location:** Missing in `vulnerable_upload.py`  
**Issue:** Doesn't verify actual file type  
**Impact:** Malicious files disguised as images

### Vulnerability 7: Information Disclosure
**Location:** `vulnerable_upload.py:95-105`  
**Issue:** Debug endpoint reveals system paths  
**Impact:** Assists targeted attacks

### Vulnerability 8: SSRF (Server-Side Request Forgery)
**Location:** `vulnerable_upload.py:108-158`  
**Issue:** No URL validation, allows `file://`, `http://localhost`  
**Impact:** Read local files, access internal network services

## 🎯 Exploitation

### Manual Exploitation

#### 1. Information Gathering
```bash
# Get system paths and flag location
curl http://localhost:8000/api/debug
```

#### 2. SSRF to Read Flag File
```bash
# Use URL import with file:// protocol
curl -X POST http://localhost:8000/api/import/vulnerable \
  -H "Content-Type: application/json" \
  -d '{"url": "file:///home/jeid/Desktop/projects/websec/data/secret.flag", "username": "attacker"}'

# Response contains filename, retrieve it:
curl http://localhost:8000/uploads/secret.flag
```

#### 3. Arbitrary File Upload
```bash
# Upload PHP web shell
curl -X POST http://localhost:8000/api/upload/vulnerable \
  -F "file=@shell.php" \
  -F "username=attacker"

# Access uploaded shell
curl http://localhost:8000/uploads/shell.php?cmd=id
```

#### 4. Path Traversal
```bash
# Write to arbitrary location
curl -X POST http://localhost:8000/api/upload/vulnerable \
  -F "file=@malicious.txt;filename=../../../tmp/pwned.txt" \
  -F "username=attacker"
```

### Automated Exploitation

```bash
# Run comprehensive exploit demonstration
python exploit.py

# Or use verification script
./verify_exploit.sh
```

## 🔒 Security Fixes

### Fix 1: Extension Whitelist
**Location:** `fixed_upload.py:32`  
**Implementation:** Only allow `.jpg`, `.jpeg`, `.png`, `.gif`

### Fix 2: Magic Byte Validation
**Location:** `fixed_upload.py:38-47`  
**Implementation:** Verify file signatures, not just extensions

### Fix 3: Randomized Filenames
**Location:** `fixed_upload.py:109`  
**Implementation:** Use UUID for filenames, prevent path traversal

### Fix 4: File Size Limits
**Location:** `fixed_upload.py:94-98`  
**Implementation:** Enforce 5MB maximum

### Fix 5: Storage Outside Webroot
**Location:** `fixed_upload.py:34`  
**Implementation:** Store in `secure_uploads/` outside document root

### Fix 6: Image Re-encoding
**Location:** `fixed_upload.py:123-146`  
**Implementation:** Use Pillow to re-encode, strips EXIF, validates format

### Fix 7: Dimension Limits
**Location:** `fixed_upload.py:130-137`  
**Implementation:** Maximum 4096x4096 pixels

### Fix 8: SSRF Mitigation
**Location:** `fixed_upload.py:222-246`  
**Implementation:**
- Only HTTPS allowed
- Block private IP ranges (10.x, 172.16.x, 192.168.x, 127.x)
- DNS resolution check before request

### Fix 9: Secure File Serving
**Location:** `fixed_upload.py:279-318`  
**Implementation:**
- Path traversal prevention
- Content-Type-Options: nosniff
- Proper Content-Type headers

## ✅ Verification

### Test Vulnerable Endpoint
```bash
chmod +x verify_exploit.sh
./verify_exploit.sh
```

**Expected:** All exploits succeed, flag captured

### Test Secure Endpoint
```bash
chmod +x verify_fix.sh
./verify_fix.sh
```

**Expected:** All exploits blocked, legitimate uploads succeed

## 🛡️ Security Recommendations

### 1. Defense-in-Depth
Implement multiple layers:
- Input validation (extension, magic bytes)
- Content sanitization (re-encoding)
- Secure storage (outside webroot)
- Access controls (authentication, authorization)

### 2. Security Headers
```python
response['X-Content-Type-Options'] = 'nosniff'
response['Content-Security-Policy'] = "default-src 'self'"
response['X-Frame-Options'] = 'DENY'
```

### 3. Image Processing
Always re-encode images to:
- Strip potentially malicious EXIF data
- Validate image structure
- Normalize format

### 4. SSRF Prevention
- Whitelist allowed protocols (HTTPS only)
- Blacklist private IP ranges
- Use DNS resolution to detect internal IPs
- Implement request timeout

### 5. Logging & Monitoring
Log all upload attempts:
- Source IP
- Filename (original and saved)
- File size
- Validation failures

### 6. Rate Limiting
Prevent abuse:
- Limit uploads per IP/user
- Implement CAPTCHA for anonymous uploads

## 📧 Submission

### Package Lab for Submission
```bash
# Create submission package with all files
python submit.py your.email@example.com
```

This creates `websec_submission.zip` containing:
- All source code
- Verification scripts
- Remediation report
- Evidence screenshots
- README

The zip file will be sent to your specified email address.

## 📊 Evidence

Screenshots and logs are captured in the `evidence/` directory:
- `exploit_success.png` - Flag capture
- `server_logs.txt` - Application logs
- `exploit_attempts.log` - Detailed exploit traces

## 🔬 Testing Checklist

- [ ] Database seeded with unique flag
- [ ] Vulnerable endpoint accepts malicious files
- [ ] SSRF successfully reads flag file
- [ ] Secure endpoint blocks all exploits
- [ ] Legitimate images upload successfully to secure endpoint
- [ ] All verification scripts pass
- [ ] Documentation complete

## 📚 Additional Resources

- [OWASP File Upload Vulnerabilities](https://owasp.org/www-community/vulnerabilities/Unrestricted_File_Upload)
- [OWASP SSRF](https://owasp.org/www-community/attacks/Server_Side_Request_Forgery)
- [Django Security](https://docs.djangoproject.com/en/4.2/topics/security/)

## ⚠️ Disclaimer

This application contains **intentional security vulnerabilities** for educational purposes only.

**DO NOT:**
- Deploy to production
- Expose to the internet
- Use vulnerable code in real applications
- Attack systems without authorization

**Educational Use Only**

## 📝 License

MIT License - For educational purposes

---

**Student ID:** STU2025  
**Lab Completion Date:** November 16, 2025  
**Port:** 8000
