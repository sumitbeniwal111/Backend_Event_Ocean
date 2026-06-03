import random
from datetime import timedelta

from django.contrib.auth import authenticate
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .models import UserProfile, EmailOTP
from .serializers import LoginSerializer, SignupSerializer, VerifyEmailSerializer


def send_otp_email(recipient_email, otp):
    subject = "Verify your email - Ocean Across Events Platform"
    message = (
        f"Your OTP for email verification is {otp}.\n\n"
        f"This OTP is valid for {settings.OTP_TTL_MINUTES} minutes.\n"
        "If you did not request this, you can ignore this email."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )


class SignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        role = serializer.validated_data['role']

        if User.objects.filter(email=email).exists():
            return Response(
                {"detail": "Email already registered", "code": "email_exists"},
                status=400
            )

        otp = str(random.randint(100000, 999999))
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=email,   # IMPORTANT
                    email=email,
                    password=password,
                    is_active=False   # block login
                )

                UserProfile.objects.create(
                    user=user,
                    role=role
                )

                EmailOTP.objects.create(
                    email=email,
                    otp=otp
                )

                send_otp_email(email, otp)
        except Exception:
            return Response(
                {"detail": "Could not send OTP email", "code": "otp_email_failed"},
                status=500,
            )

        print("OTP:", otp)

        return Response(
            {"detail": "OTP sent to email", "code": "otp_sent"},
            status=201
        )


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        otp = serializer.validated_data['otp']

        try:
            otp_obj = EmailOTP.objects.filter(email=email).latest('created_at')
        except EmailOTP.DoesNotExist:
            return Response(
                {"detail": "OTP not found", "code": "otp_not_found"},
                status=400
            )

        if otp_obj.attempts >= settings.OTP_MAX_ATTEMPTS:
            return Response(
                {"detail": "Too many attempts", "code": "otp_blocked"},
                status=400
            )

        if timezone.now() > otp_obj.created_at + timedelta(minutes=settings.OTP_TTL_MINUTES):
            return Response(
                {"detail": "OTP expired", "code": "otp_expired"},
                status=400
            )

        if otp_obj.otp != otp:
            otp_obj.attempts += 1
            otp_obj.save(update_fields=["attempts"])

            if otp_obj.attempts >= settings.OTP_MAX_ATTEMPTS:
                return Response(
                    {"detail": "Too many attempts", "code": "otp_blocked"},
                    status=400
                )

            return Response(
                {"detail": "Invalid OTP", "code": "invalid_otp"},
                status=400
            )

        user = User.objects.get(email=email)
        user.is_active = True
        user.save()

        profile = user.userprofile
        profile.email_verified = True
        profile.save()
        EmailOTP.objects.filter(email=email).delete()

        return Response(
            {"detail": "Email verified", "code": "email_verified"},
            status=200
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        try:
            user = User.objects.select_related("userprofile").get(email=email)
        except User.DoesNotExist:
            return Response(
                {"detail": "Invalid email or password", "code": "invalid_credentials"},
                status=401,
            )

        if not user.userprofile.email_verified:
            return Response(
                {"detail": "Email is not verified", "code": "email_not_verified"},
                status=401,
            )

        authenticated_user = authenticate(
            request=request,
            username=user.username,
            password=password,
        )
        if authenticated_user is None:
            return Response(
                {"detail": "Invalid email or password", "code": "invalid_credentials"},
                status=401,
            )

        refresh = RefreshToken.for_user(authenticated_user)
        return Response(
            {
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
            },
            status=200,
        )
