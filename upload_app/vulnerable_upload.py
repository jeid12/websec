"""
VULNERABLE FILE UPLOAD ENDPOINT
================================
This file contains INTENTIONAL security vulnerabilities for educational purposes.
DO NOT use this code in production environments.

Vulnerabilities included:
1. No file extension validation - accepts ANY file type
2. Uses original user-supplied filename without sanitization
3. Stores files directly in web-accessible directory
4. Only checks Content-Type header (easily spoofed)
5. No file size limits enforced
6. No magic byte validation
7. Path traversal vulnerability - allows ../ in filenames
8. Allows execution of uploaded scripts (PHP, Python, etc.)
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Profile, AdminSecret
from django.contrib.auth.models import User
import os
import json


def index(request):
    """Home page with upload form"""
    profiles = Profile.objects.all()
    return render(request, 'index.html', {'profiles': profiles})


@csrf_exempt  # VULNERABILITY: CSRF protection disabled
def vulnerable_upload(request):
    """
    VULNERABLE FILE UPLOAD ENDPOINT
    
    Vulnerabilities:
    - No extension whitelist
    - Uses original filename (path traversal)
    - Saves to webroot
    - Only checks Content-Type (spoofable)
    - No size limits
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    if 'file' not in request.FILES:
        return JsonResponse({'error': 'No file provided'}, status=400)
    
    uploaded_file = request.FILES['file']
    username = request.POST.get('username', 'anonymous')
    
    # VULNERABILITY 1: No file extension validation
    # VULNERABILITY 2: Uses original filename without sanitization
    original_filename = uploaded_file.name
    
    # VULNERABILITY 3: Only checks Content-Type header (easily spoofed)
    content_type = uploaded_file.content_type
    if not content_type or 'image' not in content_type.lower():
        # Weak check - only looks for 'image' in Content-Type
        pass  # Still allows upload even if check fails!
    
    # VULNERABILITY 4: No size limit check
    # VULNERABILITY 5: Stores directly in web-accessible directory
    upload_dir = settings.MEDIA_ROOT
    os.makedirs(upload_dir, exist_ok=True)
    
    # VULNERABILITY 6: Path traversal - uses original filename with no sanitization
    # Attacker can use ../../../etc/passwd or similar
    file_path = os.path.join(upload_dir, original_filename)
    
    # Save file
    with open(file_path, 'wb+') as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)
    
    # Get or create user profile
    user, _ = User.objects.get_or_create(username=username)
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.avatar = original_filename
    profile.save()
    
    # VULNERABILITY 7: Returns full file path in response
    file_url = f"{settings.MEDIA_URL}{original_filename}"
    
    return JsonResponse({
        'success': True,
        'filename': original_filename,
        'url': file_url,
        'message': f'File uploaded successfully for {username}'
    })


def view_profile(request, username):
    """View user profile with avatar"""
    try:
        user = User.objects.get(username=username)
        profile = Profile.objects.get(user=user)
        return render(request, 'profile.html', {'profile': profile})
    except (User.DoesNotExist, Profile.DoesNotExist):
        return HttpResponse('Profile not found', status=404)


def debug_info(request):
    """
    DEBUG endpoint - VULNERABILITY: Information disclosure
    Reveals system paths and configuration
    """
    info = {
        'base_dir': str(settings.BASE_DIR),
        'media_root': str(settings.MEDIA_ROOT),
        'media_url': settings.MEDIA_URL,
        'flag_file': str(settings.FLAG_FILE),
        'debug': settings.DEBUG,
    }
    return JsonResponse(info)


@csrf_exempt
def vulnerable_url_import(request):
    """
    VULNERABLE URL IMPORT FEATURE
    
    Allows importing images from URL - vulnerable to SSRF
    Vulnerabilities:
    - No URL validation
    - Can access internal network (localhost, 127.0.0.1, 192.168.x.x)
    - Can read local files via file:// protocol
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    try:
        data = json.loads(request.body)
        url = data.get('url')
        username = data.get('username', 'anonymous')
        
        if not url:
            return JsonResponse({'error': 'URL required'}, status=400)
        
        # VULNERABILITY: No URL validation - allows file://, http://localhost, etc.
        import urllib.request
        
        # VULNERABILITY: Follows redirects, no IP blacklisting
        response = urllib.request.urlopen(url, timeout=5)
        content = response.read()
        
        # Extract filename from URL
        filename = url.split('/')[-1] or 'imported.jpg'
        
        # VULNERABILITY: Saves with original filename, no sanitization
        upload_dir = settings.MEDIA_ROOT
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Update profile
        user, _ = User.objects.get_or_create(username=username)
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.avatar = filename
        profile.save()
        
        return JsonResponse({
            'success': True,
            'filename': filename,
            'url': f"{settings.MEDIA_URL}{filename}",
            'message': 'File imported successfully'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
