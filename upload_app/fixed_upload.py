"""
FIXED/SECURE FILE UPLOAD ENDPOINT
===================================
This file demonstrates proper secure file upload handling.

Security improvements:
1. Strict file extension whitelist
2. Magic byte validation (not just headers)
3. Randomized filenames to prevent overwrites and path traversal
4. Files stored outside webroot
5. File size and dimension limits enforced
6. EXIF data stripped from images
7. Content sanitization and re-encoding
8. IP address validation for URL imports
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Profile, AdminSecret
from django.contrib.auth.models import User
from PIL import Image
import os
import uuid
import magic
import re
from urllib.parse import urlparse
import socket
import struct


# Security configuration
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_IMAGE_DIMENSION = 4096  # pixels
SECURE_UPLOAD_DIR = settings.BASE_DIR / 'secure_uploads'  # Outside webroot

# Magic bytes for image validation
IMAGE_MAGIC_BYTES = {
    b'\xFF\xD8\xFF': 'jpg',
    b'\x89\x50\x4E\x47\x0D\x0A\x1A\x0A': 'png',
    b'\x47\x49\x46\x38': 'gif',
}


def validate_image_magic_bytes(file_content):
    """
    SECURITY FIX: Validate file by magic bytes, not just extension
    """
    for magic_bytes, file_type in IMAGE_MAGIC_BYTES.items():
        if file_content.startswith(magic_bytes):
            return file_type
    return None


def is_private_ip(ip):
    """
    SECURITY FIX: Check if IP address is private/internal
    Blocks SSRF attacks to internal network
    """
    try:
        ip_int = struct.unpack('!I', socket.inet_aton(ip))[0]
        
        # Private IP ranges
        private_ranges = [
            (struct.unpack('!I', socket.inet_aton('10.0.0.0'))[0],
             struct.unpack('!I', socket.inet_aton('10.255.255.255'))[0]),
            (struct.unpack('!I', socket.inet_aton('172.16.0.0'))[0],
             struct.unpack('!I', socket.inet_aton('172.31.255.255'))[0]),
            (struct.unpack('!I', socket.inet_aton('192.168.0.0'))[0],
             struct.unpack('!I', socket.inet_aton('192.168.255.255'))[0]),
            (struct.unpack('!I', socket.inet_aton('127.0.0.0'))[0],
             struct.unpack('!I', socket.inet_aton('127.255.255.255'))[0]),
        ]
        
        for start, end in private_ranges:
            if start <= ip_int <= end:
                return True
        return False
    except:
        return True  # Err on the side of caution


def sanitize_filename(filename):
    """
    SECURITY FIX: Remove dangerous characters from filename
    Returns only the extension for validation
    """
    # Remove path components
    filename = os.path.basename(filename)
    # Remove special characters
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    return filename


@csrf_exempt  # Still exempt for demo, but should be enabled in production
def fixed_upload(request):
    """
    SECURE FILE UPLOAD ENDPOINT
    
    Security improvements implemented:
    - Extension whitelist validation
    - Magic byte validation
    - Randomized filenames
    - Size limits
    - Image re-encoding (strips EXIF, validates format)
    - Stored outside webroot
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    if 'file' not in request.FILES:
        return JsonResponse({'error': 'No file provided'}, status=400)
    
    uploaded_file = request.FILES['file']
    username = request.POST.get('username', 'anonymous')
    
    # SECURITY FIX 1: Validate file size
    if uploaded_file.size > MAX_FILE_SIZE:
        return JsonResponse({
            'error': f'File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB'
        }, status=400)
    
    # SECURITY FIX 2: Sanitize and validate extension
    original_filename = sanitize_filename(uploaded_file.name)
    file_ext = original_filename.rsplit('.', 1)[-1].lower() if '.' in original_filename else ''
    
    if file_ext not in ALLOWED_EXTENSIONS:
        return JsonResponse({
            'error': f'Invalid file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'
        }, status=400)
    
    # SECURITY FIX 3: Read file content and validate magic bytes
    file_content = uploaded_file.read()
    detected_type = validate_image_magic_bytes(file_content)
    
    if not detected_type:
        return JsonResponse({
            'error': 'Invalid image file. Magic byte validation failed.'
        }, status=400)
    
    # SECURITY FIX 4: Use random filename to prevent overwrites and path traversal
    random_filename = f"{uuid.uuid4().hex}.{detected_type}"
    
    # SECURITY FIX 5: Store outside webroot
    os.makedirs(SECURE_UPLOAD_DIR, exist_ok=True)
    temp_path = os.path.join(SECURE_UPLOAD_DIR, random_filename)
    
    # SECURITY FIX 6: Re-encode image to strip EXIF and validate format
    try:
        # Save temporary file
        with open(temp_path, 'wb') as f:
            f.write(file_content)
        
        # Open with PIL and validate
        img = Image.open(temp_path)
        
        # SECURITY FIX 7: Validate image dimensions
        width, height = img.size
        if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
            os.remove(temp_path)
            return JsonResponse({
                'error': f'Image dimensions too large. Maximum: {MAX_IMAGE_DIMENSION}px'
            }, status=400)
        
        # SECURITY FIX 8: Re-encode image (strips EXIF, validates format)
        # Convert RGBA to RGB for JPEG
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = background
        
        # Save re-encoded image
        final_ext = 'jpg' if detected_type == 'jpg' else detected_type
        final_filename = f"{uuid.uuid4().hex}.{final_ext}"
        final_path = os.path.join(SECURE_UPLOAD_DIR, final_filename)
        
        img.save(final_path, format=final_ext.upper() if final_ext != 'jpg' else 'JPEG', quality=85)
        
        # Remove temporary file
        if os.path.exists(temp_path) and temp_path != final_path:
            os.remove(temp_path)
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return JsonResponse({
            'error': f'Invalid image file: {str(e)}'
        }, status=400)
    
    # Update user profile
    user, _ = User.objects.get_or_create(username=username)
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.avatar = final_filename
    profile.save()
    
    # SECURITY FIX 9: Don't expose internal paths
    return JsonResponse({
        'success': True,
        'message': f'File uploaded successfully for {username}',
        'file_id': final_filename
    })


@csrf_exempt
def fixed_url_import(request):
    """
    SECURE URL IMPORT ENDPOINT
    
    Security improvements:
    - URL scheme validation (only https)
    - IP address validation (blocks private IPs)
    - Proper timeout handling
    - Same security checks as file upload
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    try:
        import json
        data = json.loads(request.body)
        url = data.get('url')
        username = data.get('username', 'anonymous')
        
        if not url:
            return JsonResponse({'error': 'URL required'}, status=400)
        
        # SECURITY FIX 1: Validate URL scheme
        parsed = urlparse(url)
        if parsed.scheme not in ['https']:  # Only HTTPS allowed
            return JsonResponse({
                'error': 'Only HTTPS URLs are allowed'
            }, status=400)
        
        # SECURITY FIX 2: Resolve hostname and check for private IPs
        hostname = parsed.hostname
        if not hostname:
            return JsonResponse({'error': 'Invalid URL'}, status=400)
        
        try:
            ip_address = socket.gethostbyname(hostname)
            if is_private_ip(ip_address):
                return JsonResponse({
                    'error': 'Access to private IP addresses is blocked'
                }, status=400)
        except socket.gaierror:
            return JsonResponse({'error': 'Could not resolve hostname'}, status=400)
        
        # SECURITY FIX 3: Fetch with proper timeout and size limit
        import urllib.request
        
        request_obj = urllib.request.Request(url)
        request_obj.add_header('User-Agent', 'SecureImageImporter/1.0')
        
        with urllib.request.urlopen(request_obj, timeout=5) as response:
            # Check content length
            content_length = response.getheader('Content-Length')
            if content_length and int(content_length) > MAX_FILE_SIZE:
                return JsonResponse({
                    'error': f'File too large. Maximum: {MAX_FILE_SIZE / 1024 / 1024}MB'
                }, status=400)
            
            # Read with size limit
            content = response.read(MAX_FILE_SIZE + 1)
            if len(content) > MAX_FILE_SIZE:
                return JsonResponse({
                    'error': 'File too large'
                }, status=400)
        
        # SECURITY FIX 4: Validate magic bytes
        detected_type = validate_image_magic_bytes(content)
        if not detected_type:
            return JsonResponse({
                'error': 'Invalid image file'
            }, status=400)
        
        # SECURITY FIX 5: Use random filename
        random_filename = f"{uuid.uuid4().hex}.{detected_type}"
        os.makedirs(SECURE_UPLOAD_DIR, exist_ok=True)
        temp_path = os.path.join(SECURE_UPLOAD_DIR, random_filename)
        
        # SECURITY FIX 6: Re-encode image (same as upload)
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        img = Image.open(temp_path)
        width, height = img.size
        
        if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
            os.remove(temp_path)
            return JsonResponse({
                'error': f'Image too large. Max dimension: {MAX_IMAGE_DIMENSION}px'
            }, status=400)
        
        # Re-encode
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = background
        
        final_ext = 'jpg' if detected_type == 'jpg' else detected_type
        final_filename = f"{uuid.uuid4().hex}.{final_ext}"
        final_path = os.path.join(SECURE_UPLOAD_DIR, final_filename)
        
        img.save(final_path, format=final_ext.upper() if final_ext != 'jpg' else 'JPEG', quality=85)
        
        if os.path.exists(temp_path) and temp_path != final_path:
            os.remove(temp_path)
        
        # Update profile
        user, _ = User.objects.get_or_create(username=username)
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.avatar = final_filename
        profile.save()
        
        return JsonResponse({
            'success': True,
            'message': 'File imported and secured successfully',
            'file_id': final_filename
        })
        
    except Exception as e:
        return JsonResponse({'error': f'Import failed: {str(e)}'}, status=500)


def secure_view_file(request, file_id):
    """
    SECURITY FIX: Serve files from secure directory with validation
    """
    # Validate file_id format (UUID)
    try:
        filename = sanitize_filename(file_id)
        file_path = os.path.join(SECURE_UPLOAD_DIR, filename)
        
        # Prevent path traversal
        if not os.path.abspath(file_path).startswith(os.path.abspath(SECURE_UPLOAD_DIR)):
            return HttpResponse('Access denied', status=403)
        
        if not os.path.exists(file_path):
            return HttpResponse('File not found', status=404)
        
        # Serve file with proper content type
        with open(file_path, 'rb') as f:
            content = f.read()
            
        response = HttpResponse(content)
        
        # Set appropriate content type
        if file_id.endswith('.jpg') or file_id.endswith('.jpeg'):
            response['Content-Type'] = 'image/jpeg'
        elif file_id.endswith('.png'):
            response['Content-Type'] = 'image/png'
        elif file_id.endswith('.gif'):
            response['Content-Type'] = 'image/gif'
        else:
            response['Content-Type'] = 'application/octet-stream'
        
        # SECURITY: Prevent browser from executing content
        response['X-Content-Type-Options'] = 'nosniff'
        response['Content-Disposition'] = f'inline; filename="{filename}"'
        
        return response
        
    except Exception as e:
        return HttpResponse('Error serving file', status=500)
