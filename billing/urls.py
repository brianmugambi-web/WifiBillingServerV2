from rest_framework.routers import DefaultRouter
from .views import PlanViewSet, SessionViewSet, callback, PaymentViewSet
from django.urls import path, include


router = DefaultRouter()

router.register(r'plans', PlanViewSet, basename='plans')
router.register(r'payments', PaymentViewSet)
#router.register(r'callback', callback, basename='callback')

urlpatterns = [
        path('', include(router.urls)),
        path('callback/', callback),
        ]
