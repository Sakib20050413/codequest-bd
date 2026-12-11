from django.contrib import admin
from .models import (
    Badge,
    Certificate,
    CodeRunHistory,
    Cohort,
    Contest,
    ContestSubmission,
    Course,
    DailyActivityLog,
    Feedback,
    Game,
    GameProgress,
    Language,
    Lesson,
    MicroTask,
    SavedSnippet,
    UserProfile,
    UserProgress,
    UserSessionAudit,
)


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ("order", "name", "slug", "short_code", "category", "is_active")
    list_display_links = ("name",)
    list_editable = ("order", "is_active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class LessonInline(admin.TabularInline):
    model = Lesson
    fields = ("order", "title", "slug", "execution_type", "est_minutes", "xp")
    extra = 1
    show_change_link = True


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "language", "level", "lesson_count", "xp_reward")
    list_display_links = ("title",)
    list_editable = ("order",)
    list_filter = ("language", "level")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "course", "execution_type", "est_minutes", "xp")
    list_display_links = ("title",)
    list_editable = ("order", "est_minutes", "xp")
    list_filter = ("course__language", "course", "execution_type")
    search_fields = ("title", "body_md", "starter_code")
    fieldsets = (
        ("Structure", {"fields": ("course", "title", "slug", "order", "est_minutes", "xp", "execution_type", "video_url")}),
        ("Bite-Sized Explanation", {"fields": ("body_md", "diagram_svg", "tips_tricks")}),
        ("Interactive Task", {"fields": ("task_prompt", "starter_code", "solution", "full_syntax_game_slug")}),
        ("Validation & Hints (JSON)", {"fields": ("tests_json", "hints_json")}),
    )


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("order", "title", "slug", "category", "difficulty", "xp_per_win", "is_flagship")
    list_display_links = ("title",)
    list_editable = ("order", "xp_per_win", "is_flagship")
    search_fields = ("title", "description")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "xp", "streak", "is_pro_verified", "last_active", "theme_pref")
    search_fields = ("user__username", "user__email", "display_name", "university_batch")
    list_filter = ("role", "is_pro_verified", "theme_pref", "last_active")


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "status", "best_score", "attempts", "completed_at")
    list_filter = ("status", "completed_at")
    search_fields = ("user__username", "lesson__title")


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "xp_required")
    search_fields = ("name", "description")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("category", "user", "lesson", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("message", "email")
    readonly_fields = ("created_at",)


@admin.register(MicroTask)
class MicroTaskAdmin(admin.ModelAdmin):
    list_display = ("lesson", "task_number", "task_type", "title", "xp_reward")
    list_filter = ("task_type",)
    search_fields = ("title", "instructions")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("credential_id", "student_name", "track_slug", "mastery_score", "is_verified", "issued_at")
    list_filter = ("is_verified", "track_slug")
    search_fields = ("credential_id", "student_name", "user__username")


@admin.register(Contest)
class ContestAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "category", "language_slug", "xp_reward", "is_active", "ends_at")
    list_filter = ("category", "is_active")
    search_fields = ("title", "slug")


@admin.register(ContestSubmission)
class ContestSubmissionAdmin(admin.ModelAdmin):
    list_display = ("contest", "username", "university_batch", "score", "execution_time_ms", "submitted_at")
    list_filter = ("contest", "university_batch")
    search_fields = ("username",)


@admin.register(SavedSnippet)
class SavedSnippetAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "language", "is_public", "share_token", "updated_at")
    list_filter = ("language", "is_public")
    search_fields = ("title", "user__username", "share_token")


@admin.register(CodeRunHistory)
class CodeRunHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "source", "language", "ok", "execution_time_ms", "created_at")
    list_filter = ("source", "language", "ok")
    search_fields = ("user__username",)


@admin.register(GameProgress)
class GameProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "game", "level_number", "stars", "best_steps_or_wpm", "xp_awarded", "completed_at")
    list_filter = ("game", "stars")
    search_fields = ("user__username",)


@admin.register(DailyActivityLog)
class DailyActivityLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "xp_earned", "minutes_coded", "modules_completed", "games_cleared", "used_freeze")
    list_filter = ("used_freeze", "date")
    search_fields = ("user__username",)


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "join_code", "lead", "created_at")
    search_fields = ("name", "slug", "join_code")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(UserSessionAudit)
class UserSessionAuditAdmin(admin.ModelAdmin):
    list_display = ("user", "ip_address", "last_seen", "created_at")
    search_fields = ("user__username", "ip_address", "user_agent")
