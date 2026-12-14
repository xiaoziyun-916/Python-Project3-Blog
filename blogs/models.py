from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name="posts", verbose_name="作者")
    title = models.CharField("标题", max_length=120)
    text = models.TextField("正文", max_length=10000)
    date_added = models.DateTimeField("发布日期", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["date_added", "pk"]

    def __str__(self):
        return self.title
