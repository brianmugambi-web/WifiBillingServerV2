from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db import transaction
from .models import MikroTikRouter
from .serializers import MikroTikRouterSerializer


class MikroTikRouterViewSet(viewsets.ModelViewSet):
    """viewset for managing Mikrotik routers"""
    queryset = MikroTikRouter.objects.all()
    serializer_class = MikroTikRouterSerializer
    permission_classes= [permissions.IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'host']
    ordering_fields = ['name', 'created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


    @action(detail=True, methods=['post'])
    def test_connection(self, request, pk=None):
        """Test connection to router"""
        router = self.get_object()
        success, message = router.test_connection()
        return Response({
            'success': success,
            'message': message
            }, status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def profiles(self, request, pk=None):
        """Get all profiles for this router"""
        pass

    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        """Get all users for this router"""
        pass

