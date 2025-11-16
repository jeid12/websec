"""
URL routing for upload_app
"""
from django.urls import path
from .vulnerable_upload import (
    index, 
    vulnerable_upload, 
    view_profile, 
    debug_info,
    vulnerable_url_import
)
from .fixed_upload import (
    fixed_upload,
    fixed_url_import,
    secure_view_file
)

urlpatterns = [
    # Main pages
    path('', index, name='index'),
    path('profile/<str:username>/', view_profile, name='profile'),
    
    # Vulnerable endpoints
    path('api/upload/vulnerable', vulnerable_upload, name='vulnerable_upload'),
    path('api/import/vulnerable', vulnerable_url_import, name='vulnerable_url_import'),
    path('api/debug', debug_info, name='debug_info'),
    
    # Fixed/secure endpoints
    path('api/upload/secure', fixed_upload, name='fixed_upload'),
    path('api/import/secure', fixed_url_import, name='fixed_url_import'),
    path('secure/files/<str:file_id>', secure_view_file, name='secure_view_file'),
]
