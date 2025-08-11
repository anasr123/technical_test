from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from engine.models import Module  # pastikan model Module dari engine sudah di-import

User = get_user_model()


class Command(BaseCommand):
    help = "Seed default groups, users, and example modules"

    def handle(self, *args, **options):
        # Create Groups
        manager_group, _ = Group.objects.get_or_create(name="manager")
        user_group, _ = Group.objects.get_or_create(name="user")

        # Create Superuser (Admin)
        if not User.objects.filter(username="admin").exists():
            admin = User.objects.create_superuser(
                username="admin", email="admin@testapp.local", password="AdminPass123!"
            )
            self.stdout.write(self.style.SUCCESS("Superuser 'admin' created"))
        else:
            self.stdout.write(self.style.WARNING("Superuser 'admin' already exists"))

        # Create Manager User
        manager, created = User.objects.get_or_create(
            username="manager@testapp.local",
            defaults={"email": "manager@testapp.local"},
        )
        if created:
            manager.set_password("ManagerPass123!")
            manager.save()
            manager.groups.add(manager_group)
            self.stdout.write(self.style.SUCCESS("Manager user created"))
        else:
            self.stdout.write(self.style.WARNING("Manager user already exists"))

        # Create Regular User
        user, created = User.objects.get_or_create(
            username="user@testapp.local", defaults={"email": "user@testapp.local"}
        )
        if created:
            user.set_password("UserPass123!")
            user.save()
            user.groups.add(user_group)
            self.stdout.write(self.style.SUCCESS("Regular user created"))
        else:
            self.stdout.write(self.style.WARNING("Regular user already exists"))

        # Seed example modules (idempotent)
        modules = [
            {
                "name": "Engine Core",
                "slug": "engine",
                "app_label": "engine",
                "installed": True,
            },
            {
                "name": "Product Module",
                "slug": "product_module",
                "app_label": "product_module",
                "installed": False,
            },
        ]
        for mod_data in modules:
            mod, created = Module.objects.update_or_create(
                app_label=mod_data["app_label"],  # Gunakan app_label sebagai kunci
                defaults={
                    "name": mod_data["name"],
                    "slug": mod_data["slug"],
                    "installed": mod_data["installed"],
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Module '{mod.name}' created"))
            else:
                self.stdout.write(self.style.SUCCESS(f"Module '{mod.name}' updated"))

        self.stdout.write(self.style.SUCCESS("Seeding completed!"))
