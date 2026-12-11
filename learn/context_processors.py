from django.conf import settings
from .models import Language


def global_stats(request):
    """Lightweight global context processor — zero fake guest XP, zero heavy queries per request."""
    xp = 0
    streak = 0
    daily_goal_minutes = 15
    completed_ids = []
    display_name = ""

    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        if profile:
            xp = profile.xp
            streak = max(1, profile.streak)
            daily_goal_minutes = profile.daily_goal_minutes or 15
            display_name = profile.display_name or request.user.get_full_name() or request.user.username
        else:
            display_name = request.user.username
        completed_ids = list(
            request.user.progress.filter(status="COMPLETED").values_list("lesson_id", flat=True)
        )

    return {
        "ADMIN_URL": getattr(settings, "ADMIN_URL", "hidden-core-cms"),
        "user_xp": xp,
        "user_streak": streak,
        "daily_goal_minutes": daily_goal_minutes,
        "user_display_name": display_name,
        "completed_lesson_ids": completed_ids,
        "nav_languages": Language.objects.filter(is_active=True).order_by("order")[:10],
    }
