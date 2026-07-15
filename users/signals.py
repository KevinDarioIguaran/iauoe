from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from .models import CustomUser
import os

@receiver(pre_save, sender=CustomUser)
def store_old_profile_image(sender, instance, **kwargs):
    """Store the old profile image path before saving."""
    if instance.pk:
        try:
            old_instance = CustomUser.objects.get(pk=instance.pk)
            instance._old_profile_image = old_instance.profile_image
        except CustomUser.DoesNotExist:
            instance._old_profile_image = None
    else:
        instance._old_profile_image = None

@receiver(post_save, sender=CustomUser)
def delete_old_profile_image(sender, instance, **kwargs):
    """Delete the old profile image if it was changed."""
    if hasattr(instance, '_old_profile_image') and instance._old_profile_image:
        if instance.profile_image != instance._old_profile_image:
            if instance._old_profile_image and os.path.isfile(instance._old_profile_image.path):
                try:
                    os.remove(instance._old_profile_image.path)
                except OSError:
                    pass  

@receiver(post_delete, sender=CustomUser)
def delete_profile_image_on_user_delete(sender, instance, **kwargs):
    """Delete the profile image when the user is deleted."""
    if instance.profile_image and os.path.isfile(instance.profile_image.path):
        try:
            os.remove(instance.profile_image.path)
        except OSError:
            pass  
