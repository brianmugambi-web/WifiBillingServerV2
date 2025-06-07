from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db import transaction
from .models import MikroTikRouter, HotspotProfile, HotspotUser
from .serializers import MikroTikRouterSerializer, HotspotProfileSerializer, HotspotUserSerializer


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


class HotspotProfileViewSet(viewsets.ModelViewSet):
    """Viewset for managing hotpot profiles"""
    queryset = HotspotProfile.objects.select_related('router').all()
    serializer_class = HotspotProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['router', 'is_synced']
    search_fields = ['name']
    ordering_fields = ['name', 'created_at']
    ordering = ['-created_at']


    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """Sync profile to MikroTik router"""
        profile = self.get_object()
        success, message = profile.sync_to_mikrotik()
        return Response({
                'success': success,
                'message': message
            }, status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST)


    @action(detail=False, methods=['post'])
    def bulk_sync(self, request):
        """Bulk sync multiple profiles"""
        profile_ids = request.data.get('profile_ids', [])
        if not profile_ids:
            return Response({
                    'error': 'No profile IDs provided'
                }, status=status.HTTP_400_BAD_REQUEST)

        profiles = self.queryset.filter(id__in=profile_ids)
        result = []


        for profile in profiles:
            success, message = profile.sync_to_mikrotik()
            result.append({
                'id': profile.id,
                'name': profile.name,
                'success': success,
                'message': message
            })

        return Response({'results': results})


    @action(detail=True, methods=['delete'])
    def delete_from_router(self, request, pk=None):
        """Delete profile from MikroTik router (not from database)"""

        profile = self.get_object()
        success, message = profile.delete_from_mikrotik()
        if success:
            profile.is_synced = False
            profile.save(update_fields=['is_synced'])

        return Response({
            'success': success,
            'message': message
        }, status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST)


class HotspotUserViewSet(viewsets.ModelViewSet):
    """Viewset for managing hotspot users"""
    queryset = HotspotUser.objects.select_related('router', 'profile').all()
    serializer_class = HotspotUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['router', 'profile', 'disabled', 'is_synced']
    search_fields = ['username', 'email']
    ordering_fields = ['username', 'created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """Sync user to Mikrotik router"""
        user = self.get_object()
        success, message = user.sync_to_mikrotik()
        return Response({
            'success': success,
            'message': message
            }, status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST)


    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Bulk create users"""
        serializer = BulkCreateUserSerializer(data=request.data)
        if serializer.is_valid():
            router = serializer.validated_data['router']
            profile = serializer.validated_data['profile']
            users_data = serializer.validated_data['users']
            auto_sync = serializer.validated_data['auto_sync']
            created_users = []
            errors = []
            
            with transaction.atomic():
                for user_data in users_data:
                    try:
                        user = HotspotUser.objects.create(
                        router=router,
                        profile=profile,
                        username=user_data['username'],
                        password=user_data['password'],
                        email=user_data.get('email', ''),
                        phone=user_data.get('phone', ''),
                        comment=user_data.get('comment', '')
                        )

                        if auto_sync:
                            success, message = user.sync_to_mikrotik()
                            if not success:
                                errors.append(f"{user.username}: {message}")

                        created_users.append(user.id)

                    except Exception as e:
                        errors.append(f"{user_data['username']}: {str(e)}")

            return Response({
            'created_users': created_users,
            'errors': errors,
            'total_created': len(created_users)
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def bulk_sync(self, request):
        """Bulk sync multiple users"""
        user_ids = request.data.get('user_ids', [])
        if not user_ids:
            return Response(
                {'error': 'No user IDs provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        users = self.queryset.filter(id__in=user_ids)
        results = []

        for user in users:
            success, message = user.sync_to_mikrotik()
            results.append({
            'id': user.id,
            'username': user.username,
            'success': success,
            'message': message,
            })

        return Response({'result': results})


    @action(detail=True, methods=['delete'])
    def delete_from_router(self, request, pk=None):
        """Delete user from MikroTik router (not from database"""
        user = self.get_object()
        success, message = user.delete_from_mikrotik()
        if success:
            user.is_synced = False
            user.save(updated_fields=['is_synced'])

        return Response({
            'success': success,
            'message': message
            }, status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST)


