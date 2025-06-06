from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

router.register(r'routers', views.MikroTikRouterViewSet)

urlpatterns = router.urls
