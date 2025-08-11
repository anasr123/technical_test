from django.http import HttpResponseNotFound
from django.urls import resolve
from .models import Module

class ModuleAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Dapatkan namespace dari URL yang diakses
        resolver_match = resolve(request.path_info)
        namespace = resolver_match.namespace
        
        # Abaikan jika namespace engine atau admin
        if namespace in ['admin', 'engine', '']:
            return None
        
        # Cek apakah modul terinstall
        if not Module.objects.filter(app_label=namespace, installed=True).exists():
            return HttpResponseNotFound("Module is not installed")
        
        return None
