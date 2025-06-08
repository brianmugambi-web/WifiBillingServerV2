from rest_framework import serializers
from .models import MikroTikRouter, HotspotProfile, HotspotUser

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
        return obj.users.count()

class HotspotProfileSerializer(serializers.ModelSerializer):
    router_name = serializers.CharField(source='router.name', read_only=True)
    rate_limit = serializers.CharField(read_only=True)
    users_count = serializers.SerializerMethodField()

    class Meta:
        model = HotspotProfile
        fields = [
            'id', 'router', 'router_name', 'name', 'given_name', 'price', 'popular', 'rate_limit_upload', 'rate_limit_download',
            'rate_limit', 'session_timeout', 'idle_timeout', 'keepalive_timeout',
            'shared_users', 'mac_cookie_timeout', 'address_list', 'transparent_proxy',
            'open_status_page', 'is_synced', 'users_count', 'created_at', 'updated_at'
            ]
        read_only_fields = ['is_synced', 'created_at', 'updated_at']

    def get_users_count(self, obj):
        return obj.users.count()

    def validate(self, data):
        router = data.get('router')
        if router and not router.is_active:
            raise serializers.ValidationError("Cannot create profile for inactive router")
        return data

class HotspotUserSerializer(serializers.ModelSerializer):
    router_name = serializers.CharField(source='router.name', read_only=True)
    profile_name = serializers.CharField(source='profile.name', read_only=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = HotspotUser
        fields = [
			'id', 'router', 'router_name', 'profile', 'profile_name', 'username',
			'password', 'email', 'phone', 'comment', 'disabled', 'is_synced',
			'last_login', 'created_at', 'updated_at'
            ]
        read_only_fields = ['is_synced', 'last_login', 'created_at', 'updated_at']

    def validate(self, data):
        router = data.get('router')
        profile = data.get('profile')

        if router and profile and profile.router != router:
            raise serializers.ValidationError("Profile must belong to the same router as user")

        return data

class BulkCreateUserSerializer(serializers.Serializer):
    """Serializer for bulk user creation"""
    router = serializers.PrimaryKeyRelatedField(queryset=MikroTikRouter.objects.all())
    profile = serializers.PrimaryKeyRelatedField(queryset=HotspotProfile.objects.all())
    users = serializers.ListField(
            child=serializers.DictField(),
            min_length=1,
            max_length=100,
        )
    auto_sync = serializers.BooleanField(default=False)
    
    def validate_users(self, value):
        required_fields = ['username', 'password']
        for user_data in value:
            for field in required_fields:
                if field not in user_data:
                    raise serializers.ValidationError(f"Missing required field: {field}")
        return value
    def validate(self, data):
        router = data.get('router')
        profile = data.get('profile')

        if router and profile and profile.router != router:
            raise serializers.ValidationError("Profile must belong to the same router as user")

        return data

