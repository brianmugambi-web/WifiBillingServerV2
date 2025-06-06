from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

router.register(r'routers', views.MikroTikRouterViewSet)
router.register(r'profiles', views.HotspotProfileViewSet)

urlpatterns = router.urls
