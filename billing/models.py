from django.db import models
import uuid
from django.utils import timezone
from datetime import timedelta

class Feature(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Plan(models.Model):
    name = models.CharField(max_length=100)
    speed = models.PositiveIntegerField()
    validity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    features = models.ManyToManyField(Feature, blank=True)
    popular = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.speed} Mbps - {self.validity} hrs"

class Payment(models.Model):
    """Model to store payment information for WiFi plan purchases"""
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    payment_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    checkout_request_id = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    description = models.CharField(max_length=250, null=True, blank=True)
    transaction_id = models.CharField(max_length=255, blank=True, null=True, help_text="External payment system transaction ID")

    def __str__(self):
        return f"Payment {self.payment_id} - transaction id {self.transaction_id} amount {self.amount}"


class Session(models.Model):
    phone = models.CharField(max_length=20)
    mac_address = models.CharField(max_length=20)
    ip_address = models.GenericIPAddressField()
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=False, help_text="Whether WiFi access is currently active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="When the Wifi access expires")

    def __str__(self):
        return f"{self.phone} {self.mac_address} {self.ip_address}"

    @property
    def is_expired(self):
        """Check if session has expired"""
        # TODO check if it is still active
        expiry_time = self.created_at + timedelta(minutes=self.plan.validity)

        return timezone.now() > expiry_time
    
    def activate_session(self):
        """Activate the WiFi plan after successful payment"""
        self.is_active = True
        self.expires_at = timedelta(minutes=self.plan.validity) + timezone.now()
        self.save()
