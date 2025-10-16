from __future__ import annotations

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from importers.services import YAMLImportService


class Command(BaseCommand):
    help = 'Import products from YAML file'

    def add_arguments(self, parser):
        parser.add_argument('path', type=str, help='Path to YAML file')

    def handle(self, *args, **options):
        path = Path(options['path'])
        if not path.exists():
            raise CommandError(f'File not found: {path}')
        with path.open('rb') as f:
            result = YAMLImportService.import_stream(f)
        self.stdout.write(self.style.SUCCESS(f'Imported: {result}'))




