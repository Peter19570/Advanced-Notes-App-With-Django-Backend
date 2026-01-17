from rest_framework import generics, viewsets, permissions, views, pagination
from rest_framework.response import Response
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserProfileSerializer,
    ChangePasswordSerializer,
)
from .models import UserProfile
from .tasks import send_email


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    # helper method to handle jwt generation
    def generate_tokens(self, user):
        refresh = RefreshToken.for_user(user)
        return {"access": str(refresh.access_token), "refresh": str(refresh)}

    # helper method to contain all the tasks to be pushed to the background
    def background_task(self, user):
        send_email.delay(user.id)

    # business logic to handle register endpoint
    def perform_create(self, serializer):
        user = serializer.save()
        self.tokens = self.generate_tokens(user)
        # self.background_task(user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({"user": serializer.data, "tokens": self.tokens}, status=201)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def generate_tokens(self, user):
        refresh = RefreshToken.for_user(user)
        return {"access": str(refresh.access_token), "refresh": str(refresh)}

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = self.generate_tokens(user)
        return Response({"user": serializer.data, "tokens": tokens}, status=200)


class LogoutView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    pagination_nclass = None

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"error": "refresh token required"}, status=400)
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"msg": "refresh token blacklisted"}, status=200)


class UserProfileDetailView(viewsets.ModelViewSet):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserProfile.objects.filter(
            user=self.request.user, deleted_at__isnull=True
        )

    def perform_destroy(self, instance):
        instance.deleted_at = timezone.now()
        instance.save()


class ChangePassword(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"msg": "Password Changed"}, status=200)
