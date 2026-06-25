from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken

from users.serializers import LoginSerializer, RegisterSerializer


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Authentication"],
        summary="Register user",
        request=RegisterSerializer,
        responses={201: RegisterSerializer, 400: OpenApiResponse(description="Bad Request")},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(serializer.to_representation(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Authentication"],
        summary="Login user",
        request=LoginSerializer,
        responses={200: LoginSerializer, 401: OpenApiResponse(description="Unauthorized")},
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.to_representation(serializer.validated_data), status=status.HTTP_200_OK)


class LogoutView(APIView):
    @extend_schema(
        tags=["Authentication"],
        summary="Logout user",
        request=None,
        responses={200: OpenApiResponse(description="Logged out successfully")},
    )
    def post(self, request):
        tokens = OutstandingToken.objects.filter(user=request.user)
        for token in tokens:
            BlacklistedToken.objects.get_or_create(token=token)
        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
