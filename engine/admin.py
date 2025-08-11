from django.contrib import admin
from .models import Module

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "app_label", "installed", "version", "created_at")
    list_filter = ("installed",)
    search_fields = ("name", "slug", "app_label")
