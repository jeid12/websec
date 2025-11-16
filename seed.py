#!/usr/bin/env python3
"""
Seed script - Creates database, flag, and initial data
"""

import os
import sys
import django
import secrets
import string

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'websec.settings')
django.setup()

from django.contrib.auth.models import User
from upload_app.models import Profile, AdminSecret
from django.conf import settings


def generate_flag():
    """Generate unique per-instance flag"""
    random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(16))
    flag = f"FLAG-{settings.STUDENT_ID}-{random_part}"
    return flag


def seed_database():
    """Create initial database records and flag"""
    print("🌱 Seeding database...")
    
    # Create flag directory
    flag_dir = settings.BASE_DIR / 'data'
    os.makedirs(flag_dir, exist_ok=True)
    
    # Generate and save flag
    flag = generate_flag()
    flag_file = settings.FLAG_FILE
    
    with open(flag_file, 'w') as f:
        f.write(flag)
    
    print(f"✅ Flag created: {flag}")
    print(f"📁 Flag stored at: {flag_file}")
    
    # Store flag in database as well (alternative target)
    AdminSecret.objects.all().delete()
    AdminSecret.objects.create(key='master_flag', value=flag)
    print(f"✅ Flag also stored in AdminSecret table")
    
    # Create admin user
    admin_username = 'admin'
    admin_password = 'admin123'
    
    if User.objects.filter(username=admin_username).exists():
        User.objects.filter(username=admin_username).delete()
    
    admin_user = User.objects.create_superuser(
        username=admin_username,
        email='admin@example.com',
        password=admin_password
    )
    print(f"✅ Admin user created: {admin_username} / {admin_password}")
    
    # Create test users
    test_users = ['alice', 'bob', 'charlie']
    for username in test_users:
        if User.objects.filter(username=username).exists():
            User.objects.filter(username=username).delete()
        
        user = User.objects.create_user(username=username, password='password123')
        Profile.objects.create(user=user, bio=f"Hello, I'm {username}!")
        print(f"✅ Test user created: {username}")
    
    # Create uploads directory
    uploads_dir = settings.MEDIA_ROOT
    os.makedirs(uploads_dir, exist_ok=True)
    print(f"✅ Uploads directory created: {uploads_dir}")
    
    # Create secure uploads directory
    secure_dir = settings.BASE_DIR / 'secure_uploads'
    os.makedirs(secure_dir, exist_ok=True)
    print(f"✅ Secure uploads directory created: {secure_dir}")
    
    print("\n" + "="*60)
    print("✨ Seeding complete!")
    print("="*60)
    print(f"\n🎯 TARGET FLAG: {flag}")
    print(f"📍 Flag Location: {flag_file}")
    print(f"💾 DB Flag: AdminSecret.master_flag")
    print(f"\n🌐 Access the app at: http://localhost:8000")
    print(f"🔐 Admin panel: http://localhost:8000/admin")
    print(f"   Username: {admin_username}")
    print(f"   Password: {admin_password}")
    print("="*60 + "\n")


if __name__ == '__main__':
    seed_database()
