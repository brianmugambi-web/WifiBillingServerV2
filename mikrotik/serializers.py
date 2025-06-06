from rest_framework import serializers
from .models import MikroTikRouter, HotspotProfile

class MikroTikRouterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    owner = serializers.ReadOnlyField(source='owner.username')
    connection_status = serializers.SerializerMethodField()
    profiles_count = serializers.SerializerMethodField()
    users_count = serializers.SerializerMethodField()

    class Meta:
        model = MikroTikRouter
        fields = [
                'id', 'name', 'host', 'username', 'password', 'port', 'is_active', 'connection_status', 'owner', 'profiles_count', 'users_count', 'created_at', 'updated_at'
                ]
        read_only_fields = ['created_at', 'updated_at']

    def get_connection_status(self, obj):
        success, message = obj.test_connection()
        return {'success': success, 'message': message}

    def get_profiles_count(self, obj):
        """Get all the profiles this router has"""
        return 0
        return obj.profiles.count()

    def get_users_count(self, obj):
        """Get all users currently connected to this router"""
        # TODO remember to come back to this after you have created the HotspotUser model
        #return obj.users.count()
        return 0

class HotspotProfileSerializer(serializers.ModelSerializer):
    router_name = serializers.CharField(source='router.name', read_only=True)
    rate_limit = serializers.CharField(read_only=True)
    users_count = serializers.SerializerMethodField()

    class Meta:
        model = HotspotProfile
        fields = [
            'id', 'router', 'router_name', 'name', 'rate_limit_upload', 'rate_limit_download',
            'rate_limit', 'session_timeout', 'idle_timeout', 'keepalive_timeout',
            'shared_users', 'mac_cookie_timeout', 'address_list', 'transparent_proxy',
            'open_status_page', 'is_synced', 'users_count', 'created_at', 'updated_at'
            ]
        read_only_fields = ['is_synced', 'created_at', 'updated_at']

    def get_users_count(self, obj):
        # TODO remember to come back to this after you have created the HotspotUser model
        return 0
        #return obj.users.count()

    def validate(self, data):
        router = data.get('router')
        if router and not router.is_active:
            raise serializers.ValidationError("Cannot create profile for inactive router")
        return data
