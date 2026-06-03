from rest_framework import serializers


class SignupSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=["SEEKER", "FACILITATOR"])

    def to_internal_value(self, data):
        if "username" in data:
            raise serializers.ValidationError(
                {"username": ["This field is not allowed."]}
            )
        return super().to_internal_value(data)


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
