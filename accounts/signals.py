import os
from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Ensure each user has an associated Profile.
    """
    if created:
        Profile.objects.create(user=instance)
    else:
        # Guarantee profile exists even if user existed before signals
        Profile.objects.get_or_create(user=instance)


@receiver(pre_save, sender=Profile)
def delete_old_profile_image_on_update(sender, instance, **kwargs):
    """
    Deletes the old profile image from disk when a new image is uploaded.
    """
    if not instance.pk:
        return

    try:
        old_profile = Profile.objects.get(pk=instance.pk)
    except Profile.DoesNotExist:
        return

    old_file = old_profile.profile_image
    new_file = instance.profile_image

    if old_file and old_file != new_file:
        if os.path.isfile(old_file.path):
            try:
                os.remove(old_file.path)
            except OSError:
                pass


@receiver(post_delete, sender=Profile)
def delete_profile_image_on_delete(sender, instance, **kwargs):
    """
    Cleans up profile image file when profile is deleted.
    """
    if instance.profile_image:
        if os.path.isfile(instance.profile_image.path):
            try:
                os.remove(instance.profile_image.path)
            except OSError:
                pass
