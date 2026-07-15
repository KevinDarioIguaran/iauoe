import logging
import os
import tempfile
from pathlib import Path

from celery import shared_task
from django.core.files.base import ContentFile
from django.db import models as db_models

from library.texts.models import Codex, CodexPage

logger = logging.getLogger(__name__)


@shared_task(
    name="library.texts.tasks.process_codex_pdf",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def process_codex_pdf(self, codex_id: int, dpi: int = 200, fmt: str = 'png') -> dict:
    try:
        codex = Codex.objects.get(pk=codex_id)
    except Codex.DoesNotExist:
        logger.error("process_codex_pdf: codex_id=%s not found", codex_id)
        return {"error": "Codex not found"}

    Codex.objects.filter(pk=codex_id).update(
        status=Codex.STATUS_PROCESSING,
        task_id=self.request.id,
        error_message='',
    )

    ext = 'png' if fmt == 'png' else 'jpg'

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, 'codex.pdf')

            with open(pdf_path, 'wb') as f:
                f.write(codex.pdf_file.read())

            output_dir = os.path.join(tmpdir, 'pages')
            os.makedirs(output_dir)

            prefix = os.path.join(output_dir, 'page')

            import subprocess
            cmd = ['pdftoppm', '-r', str(dpi), '-' + fmt, pdf_path, prefix]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0:
                raise RuntimeError(f"pdftoppm failed: {result.stderr}")

            page_files = sorted(Path(output_dir).glob(f'page-*.{ext}'))

            if not page_files:
                raise RuntimeError("No page images were generated from the PDF")

            total = len(page_files)
            Codex.objects.filter(pk=codex_id).update(total_pages=total, processed_pages=0)

            batch_size = 10
            pages_to_create = []

            for i, page_file in enumerate(page_files, 1):
                with open(page_file, 'rb') as f:
                    img_data = f.read()

                img_name = f'{codex_id}_p{i:04d}.{ext}'
                content_file = ContentFile(img_data, name=img_name)

                page = CodexPage(codex=codex, page_number=i, width=0, height=0)
                page.image.save(img_name, content_file, save=False)
                pages_to_create.append(page)

                if len(pages_to_create) >= batch_size:
                    CodexPage.objects.bulk_create(pages_to_create, ignore_conflicts=True)
                    Codex.objects.filter(pk=codex_id).update(
                        processed_pages=db_models.F('processed_pages') + len(pages_to_create)
                    )
                    pages_to_create = []

            if pages_to_create:
                CodexPage.objects.bulk_create(pages_to_create, ignore_conflicts=True)
                Codex.objects.filter(pk=codex_id).update(
                    processed_pages=db_models.F('processed_pages') + len(pages_to_create)
                )

            Codex.objects.filter(pk=codex_id).update(
                status=Codex.STATUS_DONE,
                processed_pages=total,
            )

            logger.info(
                "process_codex_pdf: codex_id=%s title=%s pages=%d done",
                codex_id, codex.title, total,
            )
            return {"codex_id": codex_id, "pages": total, "status": "done"}

    except Exception as exc:
        error_msg = str(exc)[:500]
        Codex.objects.filter(pk=codex_id).update(
            status=Codex.STATUS_ERROR,
            error_message=error_msg,
        )
        logger.exception("process_codex_pdf failed for codex_id=%s", codex_id)
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))
