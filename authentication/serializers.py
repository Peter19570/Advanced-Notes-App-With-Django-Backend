from rest_framework import serializers
from .models import User, UserProfile
from django.contrib.auth import authenticate


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(write_only=True)
    email = serializers.EmailField()

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Invalid Login Credentials")
        attrs["user"] = user
        return attrs 


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "first_name",
            "last_name",
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = UserProfile
        fields = "__all__"
        read_only_fields = ["user", "created_at", "updated_at", "deleted_at"]

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", None)
        instance = super().update(instance, validated_data)
        if user_data:
            user_serializer = UserSerializer(
                instance.user, data=user_data, context=self.context, partial=True
            )
            user_serializer.is_valid(raise_exception=True)
            user_serializer.save()
        return instance

# serializer that validates and allows user change password
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["old_password"]):
            raise serializers.ValidationError({"old_password": "Incorrect Password"})
        if not attrs["new_password"] == attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Password dont match"}
            )
        return attrs

    def save(self):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save()
