import os

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand
from django.db import transaction

from learn.models import Cohort, UserProfile


class Command(BaseCommand):
    help = (
        "Create/update permanent CodeQuest Admin (Tier 3) and Learner (Tier 1) accounts strictly "
        "from environment variables using Argon2id hashing, and purge demo_learner."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Always purge any legacy passwordless demo_learner account
        deleted_demo, _ = User.objects.filter(username="demo_learner").delete()
        if deleted_demo:
            self.stdout.write(self.style.WARNING("Purged legacy demo_learner account."))

        # 2. Permanent Admin / Instructor account (Tier 3)
        admin_user_name = os.environ.get("CODEQUEST_ADMIN_USER", "sakib_admin").strip()
        admin_email = os.environ.get("CODEQUEST_ADMIN_EMAIL", "sakib@codequest-bd.com").strip()
        admin_password = os.environ.get("CODEQUEST_ADMIN_PASSWORD", "")

        if admin_password:
            admin_user, created = User.objects.get_or_create(
                username=admin_user_name,
                defaults={
                    "email": admin_email,
                    "first_name": "Md. Najmus",
                    "last_name": "Sakib Rahatul",
                    "is_staff": True,
                    "is_superuser": True,
                },
            )
            try:
                validate_password(admin_password, user=admin_user)
            except ValidationError as exc:
                self.stderr.write(
                    self.style.ERROR(f"CODEQUEST_ADMIN_PASSWORD failed validation: {'; '.join(exc.messages)}")
                )
                return
            admin_user.email = admin_email
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.is_active = True
            admin_user.set_password(admin_password)
            admin_user.save()

            prof, _ = UserProfile.objects.get_or_create(user=admin_user)
            prof.role = "INSTRUCTOR"
            prof.is_pro_verified = True
            prof.display_name = prof.display_name or "Md. Najmus Sakib Rahatul"
            prof.university_batch = prof.university_batch or "BAIUST CSE"
            prof.bio = prof.bio or "CodeQuest BD Platform Founder & CSE Systems Lead."
            prof.save()

            Cohort.objects.filter(slug="baiust-cse-19th", lead__isnull=True).update(lead=admin_user)
            hasher_prefix = admin_user.password.split("$", 1)[0]
            self.stdout.write(
                self.style.SUCCESS(
                    f"[Admin] {'Created' if created else 'Updated'} '{admin_user_name}' "
                    f"(role=INSTRUCTOR, is_staff=True, hasher={hasher_prefix})."
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING("CODEQUEST_ADMIN_PASSWORD not set in env; skipping admin password update.")
            )

        # 3. Permanent Learner account (Tier 1)
        learner_user_name = os.environ.get("CODEQUEST_LEARNER_USER", "sakib_learner").strip()
        learner_email = os.environ.get("CODEQUEST_LEARNER_EMAIL", "learner@codequest-bd.com").strip()
        learner_password = os.environ.get("CODEQUEST_LEARNER_PASSWORD", "")

        if learner_password:
            learner_user, created = User.objects.get_or_create(
                username=learner_user_name,
                defaults={
                    "email": learner_email,
                    "first_name": "Sakib",
                    "last_name": "Learner",
                    "is_staff": False,
                    "is_superuser": False,
                },
            )
            try:
                validate_password(learner_password, user=learner_user)
            except ValidationError as exc:
                self.stderr.write(
                    self.style.ERROR(f"CODEQUEST_LEARNER_PASSWORD failed validation: {'; '.join(exc.messages)}")
                )
                return
            learner_user.email = learner_email
            learner_user.is_staff = False
            learner_user.is_superuser = False
            learner_user.is_active = True
            learner_user.set_password(learner_password)
            learner_user.save()

            prof, _ = UserProfile.objects.get_or_create(user=learner_user)
            prof.role = "STUDENT"
            prof.display_name = prof.display_name or "Sakib Learner"
            prof.university_batch = prof.university_batch or "BAIUST CSE"
            prof.xp = max(prof.xp, 100)
            prof.save()

            cohort = Cohort.objects.filter(slug="baiust-cse-19th").first()
            if cohort:
                cohort.members.add(learner_user)

            hasher_prefix = learner_user.password.split("$", 1)[0]
            self.stdout.write(
                self.style.SUCCESS(
                    f"[Learner] {'Created' if created else 'Updated'} '{learner_user_name}' "
                    f"(role=STUDENT, hasher={hasher_prefix})."
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING("CODEQUEST_LEARNER_PASSWORD not set in env; skipping learner password update.")
            )
