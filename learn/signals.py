from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.db.models.signals import post_save
from django.dispatch import receiver

from .middleware import clear_login_failures, get_client_ip, record_login_failure
from .models import UserProfile, UserSessionAudit


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)
    else:
        if hasattr(instance, "profile"):
            instance.profile.save()


@receiver(user_login_failed)
def track_failed_login(sender, credentials, request=None, **kwargs):
    """Track all failed logins (including hidden Django Admin logins) in the brute-force lockout cache."""
    username = (credentials or {}).get("username", "") if isinstance(credentials, dict) else ""
    ip = get_client_ip(request) if request is not None else "127.0.0.1"
    record_login_failure(ip, username)


@receiver(user_logged_in)
def track_successful_login(sender, request, user, **kwargs):
    """Clear lockout counters and audit active session metadata upon successful sign-in."""
    if request is None:
        return
    ip = get_client_ip(request)
    clear_login_failures(ip, user.username)

    session = getattr(request, "session", None)
    if session is None:
        return
    if not session.session_key:
        session.save()
    skey = session.session_key
    if not skey:
        return

    ua = (request.META.get("HTTP_USER_AGENT") or "")[:255]
    try:
        UserSessionAudit.objects.update_or_create(
            session_key=skey,
            defaults={
                "user": user,
                "ip_address": ip if ip and ":" in ip or (ip and ip.count(".") == 3) else None,
                "user_agent": ua,
            },
        )
    except Exception:
        # Never block user sign-in if session audit table is mid-migration
        pass
