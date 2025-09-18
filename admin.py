
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Post, FaceData, Message

# 1) Register your CustomUser
admin.site.register(CustomUser, UserAdmin)

# 2) Register Post however you like
admin.site.register(Post)

# 3) Register Message
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display   = ("sender", "receiver", "text", "timestamp", "seen")
    search_fields  = ("sender__username", "receiver__username", "text")

# 4) Unregister any existing FaceData registration (just in case),
#    then register your custom FaceDataAdmin
try:
    admin.site.unregister(FaceData)
except admin.sites.NotRegistered:
    pass

@admin.register(FaceData)
class FaceDataAdmin(admin.ModelAdmin):
    list_display = ('user', 'image')
    actions      = ['delete_user_and_all_related']

    def delete_user_and_all_related(self, request, queryset):
        for face_data in queryset:
            user = face_data.user
            # delete the user, which cascades to FaceData, Posts, Messages, etc.
            user.delete()
            self.message_user(
                request,
                f"Deleted user “{user.username}” and all their related data."
            )
    delete_user_and_all_related.short_description = (
        "Delete user (cascade posts, messages, face data…)"
    )
