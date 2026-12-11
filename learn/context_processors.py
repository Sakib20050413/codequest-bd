def global_stats(request):
    """
    Lightweight global context processor:
    - Zero ADMIN_URL exposure to templates.
    - Zero dead nav_languages DB queries on every request.
    - Zero fake guest XP.
    """
    xp = 0
    streak = 0
    daily_goal_minutes = 15
    completed_ids = []
    display_name = ""
    user_role = "GUEST"

    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        if profile:
            xp = profile.xp
            streak = max(1, profile.streak)
            daily_goal_minutes = profile.daily_goal_minutes or 15
            display_name = profile.display_name or request.user.get_full_name() or request.user.username
            user_role = "INSTRUCTOR" if request.user.is_staff else (profile.role or "STUDENT")
        else:
            display_name = request.user.username
            user_role = "INSTRUCTOR" if request.user.is_staff else "STUDENT"
        completed_ids = list(
            request.user.progress.filter(status="COMPLETED").values_list("lesson_id", flat=True)
        )

    return {
        "user_xp": xp,
        "user_streak": streak,
        "daily_goal_minutes": daily_goal_minutes,
        "user_display_name": display_name,
        "user_role": user_role,
        "completed_lesson_ids": completed_ids,
    }
