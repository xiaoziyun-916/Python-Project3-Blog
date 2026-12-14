from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a = get_user_model().objects.create_user("author")
        cls.b = get_user_model().objects.create_user("reader")
        cls.post = BlogPost.objects.create(owner=cls.a, title="南区", text="原文")
        cls.edit = reverse("edit", args=[cls.post.pk])
        cls.detail = reverse("detail", args=[cls.post.pk])
        cls.data = {"title": "修改", "text": "新内容", "owner": cls.b.pk}

    def test_public(self):
        for url in ("/", self.detail):
            response = self.client.get(url)
            self.assertContains(response, "原文")
            self.assertNotContains(response, self.edit)

    def test_anonymous(self):
        for url in ("/new/", self.edit):
            for response in (self.client.get(url), self.client.post(url, self.data)):
                self.assertRedirects(response, "/accounts/login/?next=" + url)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, "原文")

    def test_signup_logout_login(self):
        pwd = "River!82_by_clouds"
        self.assertRedirects(self.client.post("/signup/", {
            "username": "river", "password1": pwd, "password2": pwd}), "/")
        self.assertEqual(self.client.get("/new/").status_code, 200)
        self.client.post("/accounts/logout/")
        self.assertEqual(self.client.get("/new/").status_code, 302)
        self.assertRedirects(self.client.post("/accounts/login/", {
            "username": "river", "password": pwd}), "/")

    def test_create(self):
        self.client.force_login(self.a)
        response = self.client.post("/new/", self.data)
        new = BlogPost.objects.get(title="修改")
        self.assertRedirects(response, reverse("detail", args=[new.pk]))
        self.assertEqual((new.owner, new.text), (self.a, "新内容"))

    def test_edit(self):
        self.client.force_login(self.a)
        self.assertContains(self.client.get(self.edit), "原文")
        before = self.post.date_added
        self.assertRedirects(self.client.post(self.edit, self.data), self.detail)
        self.post.refresh_from_db()
        self.assertEqual((self.post.owner, self.post.title, self.post.text, self.post.date_added),
                         (self.a, "修改", "新内容", before))

    def test_other_get(self):
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(self.edit).status_code, 403)

    def test_other_post(self):
        self.client.force_login(self.b)
        self.assertEqual(self.client.post(self.edit, self.data).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text, self.post.owner), ("南区", "原文", self.a))

    def test_missing(self):
        self.client.force_login(self.a)
        self.assertEqual(self.client.get("/posts/999/edit/").status_code, 404)
        self.assertEqual(self.client.get("/posts/999/").status_code, 404)

    def test_invalid(self):
        self.client.force_login(self.a)
        for data in ({}, {"title": " ", "text": "a"}, {"title": "a", "text": " "},
                     {"title": "a"*121, "text": "a"}, {"title": "a", "text": "b"*10001}):
            self.assertTrue(self.client.post(self.edit, data).context["form"].errors)
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, "原文")

    def test_limit(self):
        self.client.force_login(self.a)
        self.assertEqual(self.client.post("/new/", {"title": "a"*120, "text": "b"*10000}).status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_order(self):
        from datetime import timedelta
        second = BlogPost.objects.create(title="B", text="第二", owner=self.b)
        third = BlogPost.objects.create(title="C", text="第三", owner=self.b)
        BlogPost.objects.filter(pk=second.pk).update(date_added=self.post.date_added)
        BlogPost.objects.filter(pk=third.pk).update(date_added=self.post.date_added-timedelta(days=1))
        self.assertEqual(list(self.client.get("/").context["posts"]), [third, self.post, second])

    def test_search(self):
        for query in ("南", "原文"):
            self.assertContains(self.client.get("/", {"q": query}), "南区")
        self.assertContains(self.client.get("/", {"q": "北区"}), "没有匹配")

    def test_escape(self):
        BlogPost.objects.filter(pk=self.post.pk).update(text="<b>原文</b>")
        self.assertContains(self.client.get(self.detail), "&lt;b&gt;原文&lt;/b&gt;")

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.a)
        self.assertEqual(client.post(self.edit, self.data).status_code, 403)
        client.get(self.edit)
        token = client.cookies["csrftoken"].value
        self.assertEqual(client.post(self.edit, dict(self.data, csrfmiddlewaretoken=token)).status_code, 302)

    def test_query_count(self):
        for i in range(10):
            BlogPost.objects.create(owner=self.a, title=str(i), text="内容")
        with self.assertNumQueries(1):
            self.assertContains(self.client.get("/"), "author", count=11)

    def test_admin_demo(self):
        for _ in range(2):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(BlogPost.objects.filter(owner__username="campus_editor").count(), 2)

    def test_admin_other(self):
        admin = get_user_model().objects.create_superuser(username="chief", password=None)
        self.client.force_login(admin)
        url = reverse("admin:blogs_blogpost_change", args=[self.post.pk])
        self.assertEqual(self.client.post(url, self.data).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, "原文")
