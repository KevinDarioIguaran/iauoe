import logging
import os

from django.db.models.signals import post_delete, pre_save, post_save
from django.dispatch import receiver

from library.texts.models import Codex, CodexPage

logger = logging.getLogger(__name__)


@receiver(post_delete, sender=CodexPage)
def delete_codexpage_image(sender, instance, **kwargs):
    if instance.image:
        try:
            if os.path.isfile(instance.image.path):
                instance.image.delete(save=False)
        except Exception as e:
            logger.exception("Error deleting CodexPage image (pk=%s): %s", instance.pk, e)


@receiver(post_delete, sender=Codex)
def delete_codex_pdf(sender, instance, **kwargs):
    if instance.pdf_file:
        try:
            if os.path.isfile(instance.pdf_file.path):
                instance.pdf_file.delete(save=False)
        except Exception as e:
            logger.exception("Error deleting Codex pdf_file (pk=%s): %s", instance.pk, e)


@receiver(pre_save, sender=Codex)
def cleanup_codex_on_pdf_change(sender, instance, **kwargs):
    if not instance.pk:
        instance._pdf_changed = False
        return

    try:
        old = Codex.objects.get(pk=instance.pk)
    except Codex.DoesNotExist:
        instance._pdf_changed = False
        return

    old_name = old.pdf_file.name if old.pdf_file else ''
    new_name = instance.pdf_file.name if instance.pdf_file else ''

    if old_name and old_name != new_name:
        if old.pdf_file and os.path.isfile(old.pdf_file.path):
            try:
                old.pdf_file.delete(save=False)
            except Exception as e:
                logger.exception("Error deleting old pdf_file (pk=%s): %s", instance.pk, e)

        old.pages.all().delete()
        instance._pdf_changed = True
        instance.status = Codex.STATUS_PENDING
        instance.total_pages = 0
        instance.processed_pages = 0
        instance.error_message = ''
        instance.task_id = ''
    else:
        instance._pdf_changed = False


@receiver(post_save, sender=Codex)
def trigger_codex_processing(sender, instance, created, **kwargs):
    from library.texts.tasks import process_codex_pdf

    should_process = created or getattr(instance, '_pdf_changed', False)
    if should_process and instance.pdf_file:
        task = process_codex_pdf.delay(instance.id)
        Codex.objects.filter(pk=instance.pk).update(task_id=task.id)
