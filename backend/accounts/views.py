from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Address
from .serializers import RegisterSerializer, AddressSerializer
from .permissions import IsCustomerRole

class CustomerRegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user); token["role"] = user.role; return token
    def validate(self, attrs):
        data = super().validate(attrs)
        expected = self.context["request"].data.get("audience", "customer")
        if expected == "admin" and self.user.role not in ("ADMIN", "SUPERADMIN"):
            from rest_framework.exceptions import AuthenticationFailed
            raise AuthenticationFailed("This account is not authorized for the admin dashboard.")
        if expected != "admin" and self.user.role != "CUSTOMER":
            from rest_framework.exceptions import AuthenticationFailed
            raise AuthenticationFailed("Please sign in through the admin login page.")
        data["user"] = {"id": self.user.id, "username": self.user.username, "email": self.user.email, "first_name": self.user.first_name, "role": self.user.role}
        return data
class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
class MeView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        u = request.user
        return Response({"id": u.id, "username": u.username, "email": u.email, "first_name": u.first_name, "last_name": u.last_name, "phone": u.phone, "role": u.role})
    def patch(self, request):
        for field in ("first_name", "last_name", "phone"):
            if field in request.data: setattr(request.user, field, request.data[field])
        request.user.save(); return self.get(request)
class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def get_queryset(self): return Address.objects.filter(user=self.request.user)
    def perform_create(self, serializer): serializer.save(user=self.request.user)
