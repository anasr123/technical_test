from .models import Module

def installed_modules(request):
    return {
        'installed_modules': list(Module.objects.filter(
            installed=True
        ).values_list('app_label', flat=True))
    }
