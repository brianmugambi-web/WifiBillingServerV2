from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import routeros_api
import logging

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
                    port=self.port
                )
            return connection
        except Exception as e:
            logger.error(f"Failed to connect to {self.name}: {e}")
            return None
