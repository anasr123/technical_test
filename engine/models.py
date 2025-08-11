from django.db import models

class Module(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    app_label = models.CharField(max_length=100, unique=True)
    installed = models.BooleanField(default=False)
    version = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @classmethod
    def get_or_create_default_modules(cls):
        """
        Pastikan modul contoh ada di database (idempotent).
        """
        defaults = [
            {
                "name": "Product Module",
                "slug": "product-module",
                "app_label": "product_module",
            },
        ]
        created = []
        for d in defaults:
            # update_or_create cegah duplikasi
            obj, was_created = cls.objects.update_or_create(
                app_label=d["app_label"],
                defaults={
                    "name": d["name"],
                    "slug": d["slug"],
                },
            )
            if was_created:
                created.append(obj)
        return created
