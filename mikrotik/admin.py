from django.contrib import admin
from .models import MikroTikRouter, HotspotProfile, HotspotUser

@admin.register(MikroTikRouter)
class MikroTikRouterAdmin(admin.ModelAdmin):
    list_display = ['name', 'host', 'username', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'host']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(HotspotProfile)
class HotspotProfileAdmin(admin.ModelAdmin):
	list_display = ['name',  'given_name', 'router', 'rate_limit', 'session_timeout', 'is_synced', 'created_at']
	list_filter = ['router', 'is_synced', 'created_at']
	search_fields = ['name']
	readonly_fields = ['created_at', 'updated_at']
	actions = ['sync_to_mikrotik']

	def sync_to_mikrotik(self, request, queryset):
		for profile in queryset:
			profile.sync_to_mikrotik()
		self.message_user(request, f"{queryset.count()} profiles synced.")
	sync_to_mikrotik.short_description = "Sync selected profiles to MikroTik"

@admin.register(HotspotUser)
class HotspotUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'profile', 'router', 'email', 'disabled', 'is_synced', 'created_at']
    list_filter = ['router', 'profile', 'disabled', 'is_synced', 'created_at']
    search_fields = ['username', 'email']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['sync_to_mikrotik',  'login_to_mikrotik']

    def sync_to_mikrotik(self, request, queryset):
        for user in queryset:
            user.sync_to_mikrotik()
        self.message_user(request, f"{queryset.count()} users synced.")
    sync_to_mikrotik.short_description = "Sync selected users to MikroTik"

    def login_to_mikrotik(self, request, queryset):
        for user in queryset:
            user.login_to_mikrotik()
        self.message_user(request, f"{queryset.count()} users logedin to mikrotik.")
    login_to_mikrotik.short_descritption = "Login selected users to mikrotik"
