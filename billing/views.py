from rest_framework import viewsets, status
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Plan, Session, Payment
from .serializers import PlanSerializer, GetSessionSerializer,CreateSessionSerializer, PaymentSerializer
from utils.mpesa import make_payment, check_payment_status
from utils.credentials import generate_credentials
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from mikrotik.models import HotspotProfile, HotspotUser
import random
import string

class PlanViewSet(viewsets.ModelViewSet):
    #queryset = Plan.objects.all()
    queryset = HotspotProfile.objects.all()
    serializer_class = PlanSerializer

    def get_permissions(self):
        if self.request.method in ['GET', 'HEAD', 'OPTIONS']:
            return [AllowAny()]
        return [IsAuthenticated()]

class PaymentViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    lookup_field = 'payment_id'

    @action(detail=True, methods=['get'])
    def check_status(self, request, payment_id=None):
        """Check payment status"""
        payment = self.get_object()
        if not payment.checkout_request_id:
            return Response({"error": "Missing checkoutRequestId fro this payment."}, status=status.HTTP_400_BAD_REQUEST)

        plan_id = request.GET.get("plan")
        ip_address = request.GET.get("id")
        mac_address = request.GET.get("mac")
        username = ""
        password = ""

        if payment.status == 'completed':
            hotspot_profile = get_object_or_404(HotspotProfile, pk=plan_id)
            print("Here3")
            # Create a hotspot user
            username, password = generate_credentials(mac_address)
            print("Are we even reaching here")

            hotspot_user = HotspotUser(
                router=hotspot_profile.router,
                profile=hotspot_profile,
                username=username,
                password=password
            )
            hotspot_user.save()
            print("This is my hotspot user", hotspot_user)

            #is_synced, message = hotspot_user.sync_to_mikrotik()
            hotspot_user.sync_to_mikrotik()
            
        elif payment.status == 'pending':
            result = check_payment_status(payment.checkout_request_id)
            print(result)
            if result["status"] == "success":
                print("Here1")
                payment.status = "completed"
                # Create a a session
                # Get plan
                # I need to generate password and username
                # Sync hotspot user

                # Get hotspot profile related to plan
                # I don't even think we need plan any more we might just need to add the extra fields we need to the HotspotProfiles
                # Login user/ sync user to mikrotik
            elif result["status"] == "failed":
                payment.status = 'failed'
            elif result["status"] == "cancelled":
                payment.status = 'cancelled'

            payment.description = result["message"]
            payment.save()

        # If status is success, return some other things, create a session, and log in the user
        return Response({
            "payment_id": payment.payment_id,
            "status": payment.status,
            "message": payment.description,
            "username": username,
            "password": password,
            })
                
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = request.data

        hotspot_profile = get_object_or_404(HotspotProfile, pk=data["plan"])
        #plan = get_object_or_404(Plan, pk=data["plan"])
        #data = serializer.validated_data

        #payment_success = make_payment(data["phone"], data["plan"].price)
        success, payment = make_payment(data["phone"], hotspot_profile.price)
        if not success:
            return Response({'error': 'Payment failed'}, status=status.HTTP_402_PAYMENT_REQUIRED)

        #payment_data = serializer.validated_data
        #payment_data["checkout_request_id"] = payment["CheckoutRequestID"]
        serializer.save(checkout_request_id=payment["CheckoutRequestID"])
        #self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class SessionViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]

    queryset = Session.objects.all()
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetSessionSerializer
        return CreateSessionSerializer

    """def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
# our mpesa stuff
        # GET the plan
        # Get the amount
        data = serializer.validated_data

        payment_response = make_payment(data["phone"], data["plan"].price)
        #From here we need to create payment and stuff
        payment = Payment()
        payment.save()
        print("This is the payment we have just created", payment)
        # I need to create a plan
        print("Here from the planviewSet", payment_response)
        print("Data Here from the planviewSet", payment_response.data)
        # This will fail
        self.perform_create(serializer)"""

# Default behavior: return 201 with the created object
        #return Response(serializer.data, status=status.HTTP_201_CREATED)

@csrf_exempt
@api_view(['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def callback(request):
    print("Here, Please work", request)
    print("Here", request.data)
    # Create payment model
    # Create session model
    return Response({"message": "Hello"})
