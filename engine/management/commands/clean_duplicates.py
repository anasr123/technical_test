from django.core.management.base import BaseCommand
from engine.models import Module
from django.db.models import Count

class Command(BaseCommand):
    help = 'Clean duplicate modules based on app_label'

    def handle(self, *args, **options):
        duplicates = Module.objects.values('app_label').annotate(
            count=Count('id')
        ).filter(count__gt=1)

        if not duplicates:
            self.stdout.write(self.style.SUCCESS("No duplicates found"))
            return

        for dup in duplicates:
            app_label = dup['app_label']
            modules = Module.objects.filter(app_label=app_label).order_by('-id')
            keep_id = modules.first().id
            deleted_count = modules.exclude(id=keep_id).count()
            
            modules.exclude(id=keep_id).delete()
            
            self.stdout.write(
                self.style.WARNING(
                    f"Kept id {keep_id} for {app_label}, deleted {deleted_count} duplicates"
                )
            )
        
        self.stdout.write(self.style.SUCCESS(
            f"Cleaned {len(duplicates)} groups of duplicates"
        ))
