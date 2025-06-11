from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import routeros_api
import logging
from billing.models import Feature

logger = logging.getLogger(__name__)


class MikroTikRouter(models.Model):
    """Model to store MikroTik router connection details"""
    name = models.CharField(max_length=100, unique=True)
    host = models.GenericIPAddressField()
    username = models.CharField(max_length=50)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mikrotik_routers')
    password = models.CharField(max_length=100)
    port = models.IntegerField(default=8728)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.host})"


    def test_connection(self):
        """Test connection to RouterOS API"""
        try:
            connection = routeros_api.RouterOsApiPool(
                    self.host,
                    username=self.username,
                    password=self.password,
                    port=self.port,
                )
            connection.disconnect()
            return True, "Connection successful"
        except Exception as e:
            logger.error(f"Failed to connect to {self.name}: {e}")
            return False, str(e)

    def get_connection(self):
        """Get RouterOS API connection"""
        try:
            connection = routeros_api.RouterOsApiPool(
                    self.host,
                    username=self.username,
                    password=self.password,
                    port=self.port,
                    plaintext_login=True,
                )
            return connection
        except Exception as e:
            logger.error(f"Failed to connect to {self.name}: {e}")
            return None

class HotspotProfile(models.Model):
    """Model for hotspot user profiles"""

    OPEN_STATUS_CHOICES = [
            ('always', 'Always'),
            ('http-login', 'HTTP Login'),
            ('http-chap','HTTP CHAP'),
            ('https-login', 'HTTPS Login'),
    ]
    given_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    popular = models.BooleanField(default=False)
    features = models.ManyToManyField(Feature, blank=True)


    router = models.ForeignKey(MikroTikRouter, on_delete=models.CASCADE, related_name='profiles')
    name = models.CharField(max_length=100)
    rate_limit_upload = models.CharField(max_length=20, blank=True, help_text="e.g., 1M, 512k")
    rate_limit_download = models.CharField(max_length=20, blank=True, help_text="e.g., 2M, 1024k")
    session_timeout = models.CharField(max_length=20, blank=True, help_text="e.g., 1h, 30m, 3600")
    idle_timeout = models.CharField(max_length=20, blank=True, help_text="e.g., 10m, 600")
    keepalive_timeout = models.CharField(max_length=20, blank=True, help_text="e.g., 2m, 120")
    shared_users = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(999)])
    mac_cookie_timeout = models.CharField(max_length=20, blank=True, help_text="e.g., 3d, 1w")
    address_list = models.CharField(max_length=100, blank=True)
    transparent_proxy = models.BooleanField(default=False)
    open_status_page = models.CharField(max_length=20, choices=OPEN_STATUS_CHOICES, default='http-login')
    is_synced = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    class Meta:
        unique_together = ['router', 'name']
        ordering = ['-created_at']


    def __str__(self):
        return f"{self.router.name} - {self.name}"


    @property
    def rate_limit(self):
        """Combine upload/download rate limits"""
        if self.rate_limit_upload and self.rate_limit_download:
            return f"{self.rate_limit_upload}/{self.rate_limit_download}"
        elif self.rate_limit_upload:
            return self.rate_limit_upload
        elif self.rate_limit_download:
            return self.rate_limit_download
        return ""

    def clean(self):
        """Validate model fields"""
        if not self.router.is_active:
            raise ValidationError("Cannot create profile for inactive router")


    def sync_to_mikrotik(self):
        """Sync this profile to MikroTik router"""
        connection = self.router.get_connection()
        if not connection:
            return False, "Could not connect to router"

        try:
            params = {"name": self.name}

            if self.rate_limit:
                params["rate-limit"] = self.rate_limit
            if self.session_timeout:
                params["session-timeout"] = self.session_timeout
            if self.idle_timeout:
                params["idle-timeout"] = self.idle_timeout
            if self.keepalive_timeout:
                params["keepalive-timeout"] = self.keepalive_timeout
            if self.shared_users:
                params["shared-users"] = str(self.shared_users)
            if self.mac_cookie_timeout:
                params["mac-cookie-timeout"] = self.mac_cookie_timeout
            if self.address_list:
                params["address-list"] = self.address_list
            if self.transparent_proxy:
                params["transparent-proxy"] = "yes"

            params["open-status-page"] = self.open_status_page

            api = connection.get_api()
            hotspot_profiles = api.get_resource('/ip/hotspot/user/profile')

            print("Here", hotspot_profiles.get())

            existing = hotspot_profiles.get(name=self.name)
            if existing:
                hotspot_profiles.set(id=existing[0]['id'], **params)
            else:
                hotspot_profiles.add(**params)

            self.is_synced = True
            self.save(update_fields=['is_synced'])
            connection.disconnect()

            return True, "Profile synced successfully"
        except Exception as e:
            logger.error(f"Failed to sync profile {self.name}: {e}")
            return False, str(e)

    def delete_from_mikrotik(self):
        """Delete this profile from MikroTik router"""
        connection = self.router.get_connection()
        if not connection:
            return False, "Could not connect to router"

        try:
            api = connection.get_api()
            hotspot_profiles = api.get_resource('/ip/hostspot/user/profile')
            existing = hotspot_profiles.get(name=self.name)

            if existing:
                hotspot_profiles.remove(id=existing[0]['id'])
                connection.disconnect()
                return True, "Profile deleted from router"
            else:
                connection.disconnect()
                return False, "Profile not found on router"

        except Exception as e:
            logger.error(f"Failed to delete profile {self.name}: {e}")
            return False, str(e)

class HotspotUser(models.Model):
    """Model for hotspot users"""
    router = models.ForeignKey(MikroTikRouter, on_delete=models.CASCADE, related_name='users')
    profile = models.ForeignKey(HotspotProfile, on_delete=models.CASCADE, related_name='users')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    mac_address = models.CharField(max_length=20, null=True, blank=True)
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.EmailField(max_length=20, blank=True)
    comment = models.TextField(blank=True)
    disabled = models.BooleanField(default=False)
    is_synced = models.BooleanField(default=False)
    last_login = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['router', 'username']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.profile.name})"

    def clean(self):
        """Validate model fields"""
        if self.profile.router != self.router:
            raise ValidationError("Profile must belong to the same router as user")


    def login_to_mikrotik(self, server_name="hosprof1"):
        """Login this user to MikroTik hotspot using MAC and IP address"""
        connection = self.router.get_connection()
        if not connection:
            return False, "Could not connect to router"

        try:
            # Check if user exists in hotspot users, if not sync first
            if not self.is_synced:
                sync_result, sync_message = self.sync_to_mikrotik()
                if not sync_result:
                    return False, f"User not synced: {sync_message}"

            # Parameters for creating active hotspot session
            params = {
                "user": self.username,
                "address": self.ip_address,
                "mac-address": self.mac_address,
                "server": server_name
            }

            api = connection.get_api()
            hotspot_active = api.get_resource('/ip/hotspot/active')

            # Check if user is already logged in
            existing_session = hotspot_active.get(user=self.username)
            if existing_session:
            # User already has an active session
                connection.disconnect()
                return True, "User already logged in"

            # Create new active session
            print("Here1")
            hotspot_active.add(**params)
            print("Here2")
            existing_session = hotspot_active.get(user=self.username)
            print("Here", existing_session)
            connection.disconnect()
            return True, "User logged in successfully"

        except Exception as e:
            print('Here3')
            print(e)
            if connection:
                connection.disconnect()
            return False, f"Login failed: {str(e)}"

    def sync_to_mikrotik(self):
        """Sync this user to MikroTik router"""
        connection = self.router.get_connection()
        if not connection:
            return False, "Could not connect to router"

        try:
            params = {
                "name": self.username,
                "password": self.password,
                "profile": self.profile.name
            }

            if self.email:
                params["email"] = self.email
            if self.comment:
                params["comment"] = self.comment
            if self.disabled:
                params["disabled"] = "yes"

            api = connection.get_api()
            hotspot_users = api.get_resource('/ip/hotspot/user')

            existing = hotspot_users.get(name=self.username)
            if existing:
                hotspot_users.set(id=existing[0]['id'], **params)
            else:
                hotspot_users.add(**params)

            self.is_synced = True
            self.save(update_fields=['is_synced'])
            connection.disconnect()

            return True, "User synced successfully"

        except Exception as e:
            logger.error(f"Failed to sync user {self.username}: {e}")
            return False, str(e)

    def delete_from_mikrotik(self):
        """Delete this user from Mikrotik router"""
        connection = self.router.get_connection()
        if not connection:
            return False, "Could not connect to router"

        try:
            api = connection.get_api()
            hotspot_users = api.get_resource('/ip/hotspot/user')
            existing = hotspot_users.get(name=self.username)

            if existing:
                hotspot_users.remove(id=existing[0]['id'])
                connection.disconnect()
                return True, "User delete from router"
            else:
                connection.disconnect()
                return False, "User not found on router"

        except Exception as e:
            logger.error(f"Failed to delete user {self.username}: {e}")
            return False, str(e)
