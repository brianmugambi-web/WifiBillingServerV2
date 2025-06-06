from rest_framework import serializers
from .models import MikroTikRouter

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
        #return obj.profiles.count()

    def get_users_count(self, obj):
        """Get all users currently connected to this router"""
        #return obj.users.count()
        return 0
