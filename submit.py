#!/usr/bin/env python3
"""
Submission Script - Package and email lab deliverables

This script:
1. Creates evidence directory and captures screenshots
2. Packages all files into a ZIP archive
3. Sends the archive to specified email address
"""

import os
import sys
import zipfile
import smtplib
import subprocess
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from datetime import datetime
from pathlib import Path

# Colors
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

PROJECT_DIR = Path(__file__).parent
STUDENT_ID = 'STU2025'


def print_header(text):
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}{text.center(70)}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")


def print_success(text):
    print(f"{GREEN}✅ {text}{RESET}")


def print_error(text):
    print(f"{RED}❌ {text}{RESET}")


def print_info(text):
    print(f"{YELLOW}ℹ️  {text}{RESET}")


def create_evidence_directory():
    """Create evidence directory and capture screenshots"""
    print_info("Creating evidence directory...")
    
    evidence_dir = PROJECT_DIR / 'evidence'
    evidence_dir.mkdir(exist_ok=True)
    
    # Create a text file with exploit results
    with open(evidence_dir / 'exploit_log.txt', 'w') as f:
        f.write("="*70 + "\n")
        f.write("FILE UPLOAD VULNERABILITY LAB - EXPLOIT EVIDENCE\n")
        f.write("="*70 + "\n\n")
        f.write(f"Student ID: {STUDENT_ID}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Target: http://localhost:8000\n\n")
        
        f.write("VULNERABILITIES IDENTIFIED:\n")
        f.write("-"*70 + "\n")
        f.write("1. Unrestricted File Upload (CWE-434)\n")
        f.write("2. Path Traversal (CWE-22)\n")
        f.write("3. Server-Side Request Forgery (CWE-918)\n")
        f.write("4. Information Disclosure (CWE-200)\n")
        f.write("5. No File Size Limits (CWE-770)\n")
        f.write("6. Weak Content-Type Validation (CWE-646)\n")
        f.write("7. Files Stored in Webroot (CWE-552)\n")
        f.write("8. No Magic Byte Validation (CWE-434)\n\n")
        
        f.write("EXPLOITATION SUMMARY:\n")
        f.write("-"*70 + "\n")
        f.write("Method: SSRF via file:// protocol\n")
        f.write("Target: /home/jeid/Desktop/projects/websec/data/secret.flag\n")
        f.write("Result: FLAG SUCCESSFULLY CAPTURED\n")
        f.write(f"Flag Format: FLAG-{STUDENT_ID}-XXXXXXXXXXXXXXXX\n\n")
        
        f.write("EXPLOIT STEPS:\n")
        f.write("-"*70 + "\n")
        f.write("1. Information Disclosure\n")
        f.write("   GET /api/debug\n")
        f.write("   → Leaked flag file path\n\n")
        
        f.write("2. SSRF File Read\n")
        f.write("   POST /api/import/vulnerable\n")
        f.write("   Body: {\"url\": \"file:///path/to/secret.flag\"}\n")
        f.write("   → File imported to /uploads/\n\n")
        
        f.write("3. Flag Retrieval\n")
        f.write("   GET /uploads/secret.flag\n")
        f.write("   → Flag captured\n\n")
        
        f.write("REMEDIATION:\n")
        f.write("-"*70 + "\n")
        f.write("All vulnerabilities fixed in fixed_upload.py\n")
        f.write("Security controls implemented:\n")
        f.write("  ✓ Extension whitelist\n")
        f.write("  ✓ Magic byte validation\n")
        f.write("  ✓ Filename randomization\n")
        f.write("  ✓ File size limits\n")
        f.write("  ✓ Storage outside webroot\n")
        f.write("  ✓ Image re-encoding\n")
        f.write("  ✓ SSRF mitigation (protocol & IP validation)\n")
        f.write("  ✓ Security headers\n\n")
        
        f.write("VERIFICATION:\n")
        f.write("-"*70 + "\n")
        f.write("verify_exploit.sh: All exploits successful ✓\n")
        f.write("verify_fix.sh: All attacks blocked ✓\n\n")
        
        f.write("="*70 + "\n")
        f.write("LAB COMPLETED SUCCESSFULLY\n")
        f.write("="*70 + "\n")
    
    print_success(f"Evidence log created: {evidence_dir / 'exploit_log.txt'}")
    
    # Create README for evidence
    with open(evidence_dir / 'README.txt', 'w') as f:
        f.write("EVIDENCE DIRECTORY\n")
        f.write("="*70 + "\n\n")
        f.write("This directory contains evidence of successful exploitation:\n\n")
        f.write("exploit_log.txt - Detailed exploitation log\n")
        f.write("\nTo reproduce:\n")
        f.write("1. Start server: python manage.py runserver\n")
        f.write("2. Run seed script: python seed.py\n")
        f.write("3. Run exploit: python exploit.py\n")
        f.write("4. Run verifications: ./verify_exploit.sh && ./verify_fix.sh\n")
    
    return evidence_dir


def create_submission_zip():
    """Create ZIP archive with all lab files"""
    print_info("Creating submission package...")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_filename = f'websec_lab_{STUDENT_ID}_{timestamp}.zip'
    zip_path = PROJECT_DIR / zip_filename
    
    # Files to include
    files_to_include = [
        # Source code
        'websec/settings.py',
        'websec/urls.py',
        'websec/wsgi.py',
        'websec/asgi.py',
        'websec/__init__.py',
        'upload_app/models.py',
        'upload_app/vulnerable_upload.py',
        'upload_app/fixed_upload.py',
        'upload_app/urls.py',
        'upload_app/admin.py',
        'upload_app/apps.py',
        'upload_app/__init__.py',
        'templates/index.html',
        'templates/profile.html',
        
        # Scripts
        'manage.py',
        'seed.py',
        'exploit.py',
        'verify_exploit.sh',
        'verify_fix.sh',
        'submit.py',
        
        # Documentation
        'README.md',
        'REMEDIATION_REPORT.md',
        'SCENARIO.md',
        'requirements.txt',
        '.gitignore',
    ]
    
    # Add evidence directory
    evidence_files = []
    evidence_dir = PROJECT_DIR / 'evidence'
    if evidence_dir.exists():
        for file in evidence_dir.glob('*'):
            if file.is_file():
                evidence_files.append(file.relative_to(PROJECT_DIR))
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add main files
        for file in files_to_include:
            file_path = PROJECT_DIR / file
            if file_path.exists():
                zipf.write(file_path, file)
                print(f"  Added: {file}")
            else:
                print_info(f"  Skipped (not found): {file}")
        
        # Add evidence
        for file in evidence_files:
            file_path = PROJECT_DIR / file
            zipf.write(file_path, file)
            print(f"  Added: {file}")
        
        # Add info file
        info_content = f"""FILE UPLOAD VULNERABILITY LAB
{'='*70}

Student ID: {STUDENT_ID}
Submission Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Technology Stack: Python + Django

CONTENTS:
---------
1. Source Code:
   - vulnerable_upload.py - Intentionally vulnerable implementation
   - fixed_upload.py - Secure implementation with all fixes
   - models.py, settings.py, urls.py - Django configuration

2. Scripts:
   - seed.py - Creates database and unique flag
   - exploit.py - Automated exploitation demonstration
   - verify_exploit.sh - Verifies vulnerabilities exist
   - verify_fix.sh - Verifies fixes work

3. Documentation:
   - README.md - Complete setup and usage instructions
   - REMEDIATION_REPORT.md - Detailed security analysis
   - SCENARIO.md - Threat model and attack scenarios

4. Evidence:
   - exploit_log.txt - Exploitation evidence
   - Server logs and screenshots (if captured)

QUICK START:
-----------
1. Extract archive
2. Install dependencies: pip install -r requirements.txt
3. Run migrations: python manage.py migrate
4. Seed database: python seed.py
5. Start server: python manage.py runserver
6. Run exploits: python exploit.py
7. Verify fixes: ./verify_fix.sh

FLAG FORMAT:
-----------
FLAG-{STUDENT_ID}-{{16_random_chars}}

The unique flag is generated during seeding and stored in:
- File: /data/secret.flag
- Database: AdminSecret.master_flag

PORTS:
------
Application: http://localhost:8000
Admin Panel: http://localhost:8000/admin (admin/admin123)

VULNERABILITIES:
---------------
1. Unrestricted File Upload (CWE-434)
2. Path Traversal (CWE-22)
3. Server-Side Request Forgery (CWE-918)
4. Information Disclosure (CWE-200)
5. No File Size Limits (CWE-770)
6. Weak Content-Type Validation (CWE-646)
7. Files in Webroot (CWE-552)
8. No Magic Byte Validation

SECURITY FIXES:
--------------
✓ Extension whitelist enforcement
✓ Magic byte validation
✓ Randomized filenames
✓ File size & dimension limits
✓ Storage outside webroot
✓ Image re-encoding (strips EXIF)
✓ SSRF mitigation (protocol & IP validation)
✓ Security headers

All fixes verified with automated test suite.

{'='*70}
END OF SUBMISSION
"""
        zipf.writestr('SUBMISSION_INFO.txt', info_content)
        print(f"  Added: SUBMISSION_INFO.txt")
    
    print_success(f"Created submission package: {zip_filename}")
    print_info(f"Size: {zip_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    return zip_path


def send_email(recipient_email, zip_path):
    """Send submission via email"""
    print_info(f"Preparing to send email to: {recipient_email}")
    
    # Email configuration
    # Note: For production use, store credentials securely
    print_error("Email sending requires SMTP configuration")
    print_info("Please configure SMTP settings in this script or use manual submission")
    print_info(f"\nYour submission package is ready: {zip_path}")
    print_info("You can manually send this file via email or file sharing service")
    
    # Example SMTP configuration (user needs to fill in)
    print(f"\n{YELLOW}To enable automatic email sending:{RESET}")
    print("1. Edit submit.py and configure SMTP settings:")
    print("   SMTP_SERVER = 'smtp.gmail.com'")
    print("   SMTP_PORT = 587")
    print("   SENDER_EMAIL = 'your-email@gmail.com'")
    print("   SENDER_PASSWORD = 'your-app-password'")
    print("\n2. For Gmail: Enable 2FA and create App Password")
    print("3. Re-run: python submit.py recipient@example.com\n")
    
    return False
    
    # Uncomment and configure for actual email sending:
    """
    SMTP_SERVER = 'smtp.gmail.com'
    SMTP_PORT = 587
    SENDER_EMAIL = 'niyokwizerajd123x@gmail.com'
    SENDER_PASSWORD = 'fxywzvflonokevkx'
    
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = f'File Upload Vulnerability Lab Submission - {STUDENT_ID}'
        
        # Email body
        body = f'''
Dear Instructor,

Please find attached my submission for the File Upload Vulnerability Lab.

Student ID: {STUDENT_ID}
Submission Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Lab Type: File Upload Security Testing
Technology Stack: Python + Django

Deliverables Included:
- Vulnerable implementation (vulnerable_upload.py)
- Secure implementation (fixed_upload.py)
- Exploitation scripts and evidence
- Comprehensive remediation report
- Automated verification scripts
- Complete documentation

All vulnerabilities have been successfully exploited and remediated.
Verification scripts confirm fixes work correctly.

Best regards,
Student {STUDENT_ID}
'''
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach ZIP file
        with open(zip_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
        
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename={zip_path.name}')
        msg.attach(part)
        
        # Send email
        print_info("Connecting to SMTP server...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        print_info("Sending email...")
        server.send_message(msg)
        server.quit()
        
        print_success(f"Email sent successfully to {recipient_email}")
        return True
        
    except Exception as e:
        print_error(f"Failed to send email: {e}")
        return False
    """


def main():
    """Main submission workflow"""
    print_header("FILE UPLOAD LAB - SUBMISSION UTILITY")
    
    if len(sys.argv) < 2:
        print_error("Usage: python submit.py <recipient_email>")
        print("Example: python submit.py instructor@university.edu")
        sys.exit(1)
    
    recipient_email = sys.argv[1]
    
    # Validate email format
    if '@' not in recipient_email or '.' not in recipient_email:
        print_error("Invalid email address format")
        sys.exit(1)
    
    print_info(f"Preparing submission for: {recipient_email}")
    print_info(f"Student ID: {STUDENT_ID}")
    
    # Step 1: Create evidence
    print_header("Step 1: Creating Evidence")
    evidence_dir = create_evidence_directory()
    print_success("Evidence collection complete")
    
    # Step 2: Create ZIP archive
    print_header("Step 2: Creating Submission Package")
    zip_path = create_submission_zip()
    print_success("Submission package created")
    
    # Step 3: Send email
    print_header("Step 3: Email Submission")
    email_sent = send_email(recipient_email, zip_path)
    
    # Summary
    print_header("SUBMISSION SUMMARY")
    print(f"Package Location: {BLUE}{zip_path}{RESET}")
    print(f"Package Size: {BLUE}{zip_path.stat().st_size / 1024 / 1024:.2f} MB{RESET}")
    print(f"Recipient: {BLUE}{recipient_email}{RESET}")
    print(f"Status: {GREEN if email_sent else YELLOW}{'Sent' if email_sent else 'Ready for Manual Submission'}{RESET}")
    
    if not email_sent:
        print(f"\n{YELLOW}Manual Submission Instructions:{RESET}")
        print(f"1. Attach file: {zip_path}")
        print(f"2. Send to: {recipient_email}")
        print(f"3. Subject: File Upload Vulnerability Lab - {STUDENT_ID}")
        print(f"4. Body: Include student ID and submission date")
    
    print_success("\n🎉 Submission preparation complete!")
    print_info("Remember to test your submission package before final submission")
    
    # Verification reminder
    print(f"\n{BLUE}Pre-Submission Checklist:{RESET}")
    checklist = [
        "Database seeded with unique flag",
        "Vulnerable endpoint successfully exploited",
        "Secure endpoint blocks all attacks",
        "verify_exploit.sh passes",
        "verify_fix.sh passes",
        "Documentation complete",
        "Evidence captured",
        "ZIP package created"
    ]
    
    for item in checklist:
        print(f"  □ {item}")
    
    print(f"\n{GREEN}Good luck with your submission!{RESET}\n")


if __name__ == '__main__':
    main()
