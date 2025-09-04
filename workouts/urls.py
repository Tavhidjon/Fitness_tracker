from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from .views import WorkoutViewSet, ExerciseViewSet

# Create the main router
router = routers.DefaultRouter()
router.register(r'workouts', WorkoutViewSet, basename='workout')

# Create nested routers
workout_router = routers.NestedDefaultRouter(router, r'workouts', lookup='workout')
workout_router.register(r'exercises', ExerciseViewSet, basename='workout-exercises')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(workout_router.urls)),
]
