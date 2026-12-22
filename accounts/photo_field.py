from django import forms
from django.conf import settings

# Pillow is not used on Cloudflare; there Cloudflare Images checks the file (cloudflare/images.py).
PhotoField = forms.FileField if settings.CLOUDFLARE else forms.ImageField
