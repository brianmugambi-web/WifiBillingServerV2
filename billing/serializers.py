from rest_framework import serializers
from .models import Plan, Feature, Session, Payment
from mikrotik.models import HotspotProfile


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ['id', 'name']

"""class PlanSerializer(serializers.ModelSerializer):
    features = FeatureSerializer(many=True, read_only=True)

    class Meta:
        model = Plan
        fields = ['id', 'name', 'speed', 'validity', 'price', 'features', 'popular', 'created_at']"""

class PlanSerializer(serializers.ModelSerializer):
    features = FeatureSerializer(many=True, read_only=True)

    class Meta:
        model = HotspotProfile
        fields = ['id', 'name', 'given_name', 'rate_limit_upload', 'rate_limit_download', 'session_timeout', 'price', 'features', 'popular', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['payment_id', 'amount', 'status', 'transaction_id', 'checkout_request_id']
        read_only_fields = ['amount', 'checkout_request_id']

class GetSessionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(many=True, read_only=True)

    class Meta:
        model = Session
        fields = ['id', 'phone', 'mac_address', 'ip_address', 'plan', 'is_active', 'expires_at', 'payment']

class CreateSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ['id', 'phone', 'mac_address', 'ip_address', 'plan', 'is_active', 'expires_at', 'payment']
        read_only_fields = ['payment', 'expires_at']
