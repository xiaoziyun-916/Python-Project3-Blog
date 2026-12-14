from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(
        name="BlogPost",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True,
                                       serialize=False, verbose_name="ID")),
            ("title", models.CharField("标题", max_length=120)),
            ("text", models.TextField("正文", max_length=10000)),
            ("date_added", models.DateTimeField("发布日期", auto_now_add=True, db_index=True)),
            ("owner", models.ForeignKey(to=settings.AUTH_USER_MODEL, related_name="posts",
                                        verbose_name="作者", on_delete=models.CASCADE)),
        ],
        options={"ordering": ["date_added", "pk"]},
    )]
