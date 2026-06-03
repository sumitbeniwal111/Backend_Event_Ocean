from rest_framework.routers import DefaultRouter
from .views import EventViewSet,EnrollInEventView,UpcomingEnrollmentsView, PastEnrollmentsView, EventSearchView, MyEventsWithCountsView

from django.urls import path
router = DefaultRouter()
router.register(r'events', EventViewSet, basename='events')

urlpatterns = router.urls
urlpatterns += [
    path('events/<int:event_id>/enroll/', EnrollInEventView.as_view()),
    path('enrollments/upcoming/', UpcomingEnrollmentsView.as_view()),
    path('enrollments/past/', PastEnrollmentsView.as_view()),
    path('search/events/', EventSearchView.as_view()),
    path('facilitator/my-events/', MyEventsWithCountsView.as_view()),
]