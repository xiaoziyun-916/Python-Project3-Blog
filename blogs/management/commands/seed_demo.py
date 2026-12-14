import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import Client
from django.urls import reverse

from blogs.models import BlogPost


class Command(BaseCommand):
    help = "Create two posts through local Django admin views on first run."

    @transaction.atomic
    def handle(self, **options):
        users = get_user_model().objects
        if users.filter(username="campus_editor").exists():
            self.stdout.write("campus_editor exists. No data changed.")
            return
        password = secrets.token_urlsafe(18)
        editor = users.create_superuser(username="campus_editor", password=password)
        client = Client()
        client.force_login(editor)
        for title, text in [
            ("南区的雨", "下课时雨还没停。沿连廊走到图书馆，书包里那本借来的书一点没湿。"),
            ("把一次调试写下来", "两篇文章的发布时间相同，谁排在前面？我给排序加了第二个条件：文章编号。"),
        ]:
            response = client.post(reverse("admin:blogs_blogpost_add"),
                                   {"title": title, "text": text, "_save": "保存"})
            if response.status_code != 302 or not BlogPost.objects.filter(
                owner=editor, title=title, text=text
            ).exists():
                raise CommandError("Admin form failed. Changes rolled back.")
        client.logout()
        self.stdout.write("Two admin posts created. Login: campus_editor")
        self.stdout.write("One-time display of local password: " + password)
