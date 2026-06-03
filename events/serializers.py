from rest_framework import serializers
from .models import Enrollment, Event


class EventSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        starts_at = attrs.get("starts_at", getattr(self.instance, "starts_at", None))
        ends_at = attrs.get("ends_at", getattr(self.instance, "ends_at", None))
        capacity = attrs.get("capacity", getattr(self.instance, "capacity", None))

        if starts_at and ends_at and ends_at <= starts_at:
            raise serializers.ValidationError("ends_at must be after starts_at.")

        if capacity is not None and capacity <= 0:
            raise serializers.ValidationError("capacity must be greater than 0.")

        return attrs

    class Meta:
        model = Event
        fields = "__all__"
        read_only_fields = ("created_by", "created_at")


class EventMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ("id", "title", "language", "location", "starts_at", "ends_at")


class EnrollmentSerializer(serializers.ModelSerializer):
    event = EventMiniSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ("id", "event", "status", "created_at")


class FacilitatorEventSerializer(serializers.ModelSerializer):
    total_enrollments = serializers.IntegerField(read_only=True)
    available_seats = serializers.IntegerField(read_only=True)

    class Meta:
        model = Event
        fields = (
            "id",
            "title",
            "language",
            "location",
            "starts_at",
            "ends_at",
            "capacity",
            "total_enrollments",
            "available_seats",
        )
