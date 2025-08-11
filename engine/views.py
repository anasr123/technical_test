from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.core.management import call_command
from django.db import transaction, connection

from .models import Module


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name="manager").exists()


def module_list(request):
    """
    Show modules dan actions. Public & User hanya read; manager crud.
    """
    # selalu ada dan terupdate
    Module.get_or_create_default_modules()

    # Ambil semua modul KECUALI yang bernama 'engine'
    modules = Module.objects.exclude(app_label="engine")
    is_manager = (
        request.user.groups.filter(name="manager").exists()
        if request.user.is_authenticated
        else False
    )
    return render(
        request,
        "engine/module_list.html",
        {
            "modules": modules,
            "is_manager": is_manager,
        },
    )


def dashboard_index(request):
    # Ambil semua app_label modul yang diinstall
    installed_modules = Module.objects.filter(installed=True).values_list(
        "app_label", flat=True
    )
    return render(
        request,
        "dashboard.html",
        {
            "installed_modules": list(installed_modules),
        },
    )


@login_required
def install_module(request, slug):
    if not is_manager(request.user):
        return HttpResponseForbidden("Only manager can install modules.")

    mod = get_object_or_404(Module, slug=slug)
    if mod.installed:
        messages.info(request, f"{mod.name} already installed.")


@login_required
def install_module(request, slug):
    if not is_manager(request.user):
        return HttpResponseForbidden("Only manager can install modules.")

    mod = get_object_or_404(Module, slug=slug)
    if mod.installed:
        messages.info(request, f"{mod.name} already installed.")
        return redirect("engine:module_list")

    try:
        # Jalankan migrasi dengan lebih aman
        call_command("makemigrations", mod.app_label, interactive=False)
        call_command("migrate", mod.app_label, verbosity=1)

        # Setelah migrasi berhasil, tandai sebagai terinstall
        mod.installed = True
        mod.save()

        messages.success(request, f"{mod.name} installed successfully.")
    except Exception as e:
        messages.error(request, f"Failed to install {mod.name}: {e}")

    return redirect("engine:module_list")


@login_required
def upgrade_module(request, slug):
    if not is_manager(request.user):
        return HttpResponseForbidden("Only manager can upgrade modules.")

    mod = get_object_or_404(Module, slug=slug)
    if not mod.installed:
        messages.warning(request, f"{mod.name} is not installed. Please install first.")
        return redirect("engine:module_list")

    try:
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA foreign_keys = OFF;")

        with transaction.atomic():
            call_command(
                "makemigrations", mod.app_label, interactive=False, verbosity=0
            )

            call_command("migrate", mod.app_label, verbosity=0)

            messages.success(request, f"{mod.name} upgraded successfully!")

    except Exception as e:
        messages.error(request, f"Failed to upgrade {mod.name}: {str(e)}")
    finally:
        with connection.cursor() as cursor:
            cursor.execute("PRAGMA foreign_keys = ON;")

    return redirect("engine:module_list")


@login_required
def uninstall_module(request, slug):
    if not is_manager(request.user):
        return HttpResponseForbidden("Only manager can uninstall modules.")

    mod = get_object_or_404(Module, slug=slug)
    if not mod.installed:
        messages.info(request, f"{mod.name} is not installed.")
        return redirect("engine:module_list")

    #  Hanya penanda.
    mod.installed = False
    mod.save()
    messages.warning(request, f"{mod.name} uninstalled (landing will be inaccessible).")
    return redirect("engine:module_list")
