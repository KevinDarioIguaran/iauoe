import os
import subprocess
import tempfile
import urllib.request
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from library.texts.models import Codex, CodexPage


class Command(BaseCommand):
    help = 'Descarga un PDF de un códex y lo divide en páginas individuales'

    def add_arguments(self, parser):
        parser.add_argument('codex_id', type=int, help='ID del Codex en la DB')
        parser.add_argument('--url', type=str, default='', help='URL del PDF a descargar')
        parser.add_argument('--pdf', type=str, default='', help='Ruta local al PDF')
        parser.add_argument('--dpi', type=int, default=200, help='DPI para conversión (default: 200)')
        parser.add_argument('--start', type=int, default=1, help='Página inicial (default: 1)')
        parser.add_argument('--end', type=int, default=0, help='Página final (0=todas, default: 0)')
        parser.add_argument('--format', choices=['png', 'jpg'], default='png', help='Formato de imagen (default: png)')
        parser.add_argument('--clear', action='store_true', help='Eliminar páginas existentes antes de importar')

    def handle(self, *args, **options):
        codex_id = options['codex_id']
        url = options['url']
        pdf_path = options['pdf']
        dpi = options['dpi']
        start = options['start']
        end = options['end']
        fmt = options['format']
        clear = options['clear']

        try:
            codex = Codex.objects.get(pk=codex_id)
        except Codex.DoesNotExist:
            raise CommandError(f'Codex con id {codex_id} no existe')

        if not url and not pdf_path and not codex.pdf_file:
            raise CommandError('Debes especificar --url, --pdf, o el Codex debe tener un PDF subido')

        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_file = os.path.join(tmpdir, 'codex.pdf')

            if pdf_path:
                self.stdout.write(f'Usando PDF local: {pdf_path}')
                subprocess.run(['cp', pdf_path, pdf_file], check=True)
            else:
                download_url = url or codex.pdf_file.url
                if not download_url.startswith('http'):
                    download_url = request.build_absolute_uri(download_url)
                self.stdout.write(f'Descargando PDF desde: {download_url}')
                urllib.request.urlretrieve(download_url, pdf_file)

            if clear:
                deleted = CodexPage.objects.filter(codex=codex).delete()
                self.stdout.write(f'Eliminadas {deleted[0]} páginas existentes')

            existing = set(
                CodexPage.objects.filter(codex=codex).values_list('page_number', flat=True)
            )

            output_dir = os.path.join(tmpdir, 'pages')
            os.makedirs(output_dir)

            ext = 'png' if fmt == 'png' else 'jpg'
            prefix = os.path.join(output_dir, 'page')

            self.stdout.write(f'Convirtiendo PDF a imágenes ({dpi} DPI)...')

            cmd = [
                'pdftoppm',
                '-r', str(dpi),
                '-' + fmt,
            ]

            if start > 1:
                cmd.extend(['-f', str(start)])
            if end > 0:
                cmd.extend(['-l', str(end)])

            cmd.extend([pdf_file, prefix])

            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise CommandError(f'Error en pdftoppm: {result.stderr}')

            page_files = sorted(Path(output_dir).glob(f'page-*.{ext}'))

            if not page_files:
                raise CommandError('No se generaron páginas del PDF')

            total = len(page_files)
            self.stdout.write(f'Generadas {total} imágenes. Guardando en la base de datos...')

            batch_size = 50
            pages_to_create = []

            for i, page_file in enumerate(page_files, 1):
                page_num = start + i - 1 if start > 1 else i

                if page_num in existing and not clear:
                    continue

                with open(page_file, 'rb') as f:
                    img_data = f.read()

                img_name = f'{codex_id}_p{page_num:04d}.{ext}'
                content_file = ContentFile(img_data, name=img_name)

                page = CodexPage(
                    codex=codex,
                    page_number=page_num,
                    width=0,
                    height=0,
                )
                page.image.save(img_name, content_file, save=False)
                pages_to_create.append(page)

                if len(pages_to_create) >= batch_size:
                    CodexPage.objects.bulk_create(pages_to_create, ignore_conflicts=True)
                    pages_to_create = []
                    self.stdout.write(f'  Guardadas {min(i, total)}/{total} páginas...')

            if pages_to_create:
                CodexPage.objects.bulk_create(pages_to_create, ignore_conflicts=True)

            saved = CodexPage.objects.filter(codex=codex).count()
            self.stdout.write(self.style.SUCCESS(
                f'Listo: {saved} páginas guardadas para "{codex.title}"'
            ))
