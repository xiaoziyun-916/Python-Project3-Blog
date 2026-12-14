from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "date_added")
    search_fields = ("title", "text")
    fields = ("title", "text")
    actions = None

    def save_model(self, request, obj, form, change):
        if not change:
            obj.owner = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (
            obj is None or obj.owner_id == request.user.pk
        )

    def has_delete_permission(self, request, obj=None):
        return False
