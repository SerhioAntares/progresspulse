from django.contrib import admin
from .models import Profile

class Profile_settings(admin.ModelAdmin):
    list_display = ['user']
    search_fields = ['user__username']

admin.site.register(Profile, Profile_settings)