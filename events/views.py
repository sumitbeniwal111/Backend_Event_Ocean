from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .serializers import EventSerializer, EnrollmentSerializer, FacilitatorEventSerializer
from accounts.permissions import IsFacilitator, IsSeeker

from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Event, Enrollment

from django.utils import timezone
from rest_framework.generics import ListAPIView
from django.db.models import Q, Count, F, Value

from django.db.models.functions import Coalesce


class EventViewSet(ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated, IsFacilitator]

    def get_queryset(self):
        return Event.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class EnrollInEventView(APIView):
    permission_classes = [IsAuthenticated, IsSeeker]

    def post(self, request, event_id):
        event = get_object_or_404(Event, id=event_id)

        # Check if already enrolled
        if Enrollment.objects.filter(
            event=event,
            seeker=request.user,
            status="ENROLLED",
        ).exists():
            return Response(
                {"detail": "Already enrolled", "code": "already_enrolled"},
                status=400
            )

        # Check capacity
        if event.capacity is not None:
            enrolled_count = Enrollment.objects.filter(event=event, status='ENROLLED').count()
            if enrolled_count >= event.capacity:
                return Response(
                    {"detail": "Event is full", "code": "event_full"},
                    status=400
                )

        enrollment = Enrollment.objects.create(
            event=event,
            seeker=request.user
        )

        serializer = EnrollmentSerializer(enrollment)
        return Response(serializer.data, status=201)


class UpcomingEnrollmentsView(ListAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsSeeker]

    def get_queryset(self):
        return Enrollment.objects.filter(
            seeker=self.request.user,
            status="ENROLLED",
            event__ends_at__gte=timezone.now()
        ).select_related("event").order_by('event__starts_at')


class PastEnrollmentsView(ListAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsSeeker]

    def get_queryset(self):
        return Enrollment.objects.filter(
            seeker=self.request.user,
            status="ENROLLED",
            event__ends_at__lt=timezone.now()
        ).select_related("event").order_by('-event__ends_at')


class EventSearchView(ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated, IsSeeker]

    def get_queryset(self):
        queryset = Event.objects.filter(
            ends_at__gte=timezone.now()  # only upcoming events
        )

        # Query params
        location = self.request.query_params.get('location')
        language = self.request.query_params.get('language')
        starts_after = self.request.query_params.get('starts_after')
        starts_before = self.request.query_params.get('starts_before')
        q = self.request.query_params.get('q')

        # Filter by location
        if location:
            queryset = queryset.filter(location__icontains=location)

        # Filter by language
        if language:
            queryset = queryset.filter(language__iexact=language)

        # Filter start date (after)
        if starts_after:
            queryset = queryset.filter(starts_at__gte=starts_after)

        # Filter start date (before)
        if starts_before:
            queryset = queryset.filter(starts_at__lte=starts_before)

        # Search in title or description
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q)
            )

        # Order by upcoming events first
        return queryset.order_by('starts_at')


class MyEventsWithCountsView(ListAPIView):
    serializer_class = FacilitatorEventSerializer
    permission_classes = [IsAuthenticated, IsFacilitator]

    def get_queryset(self):
        return (
            Event.objects
            .filter(created_by=self.request.user)
            .annotate(
                total_enrollments=Count(
                    'enrollment',
                    filter=Q(enrollment__status='ENROLLED')
                ),
                available_seats=Coalesce(
                    F('capacity') - Count(
                        'enrollment',
                        filter=Q(enrollment__status='ENROLLED')
                    ),
                    Value(None)
                )
            )
            .order_by("starts_at")
        )
