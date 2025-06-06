from django.contrib import admin
from .models import MikroTikRouter, HotspotProfile

@admin.register(MikroTikRouter)
class MikroTikRouterAdmin(admin.ModelAdmin):
    list_display = ['name', 'host', 'username', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'host']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(HotspotProfile)
class HotspotProfileAdmin(admin.ModelAdmin):
	list_display = ['name', 'router', 'rate_limit', 'session_timeout', 'is_synced', 'created_at']
	list_filter = ['router', 'is_synced', 'created_at']
	search_fields = ['name']
	readonly_fields = ['created_at', 'updated_at']
	actions = ['sync_to_mikrotik']

	def sync_to_mikrotik(self, request, queryset):
		for profile in queryset:
			profile.sync_to_mikrotik()
		self.message_user(request, f"{queryset.count()} profiles synced.")
	sync_to_mikrotik.short_description = "Sync selected profiles to MikroTik"
