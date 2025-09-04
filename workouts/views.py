from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta
from .models import Workout, Exercise
from .serializers import WorkoutSerializer, ExerciseSerializer, WorkoutDetailSerializer, WorkoutSummarySerializer


class WorkoutViewSet(viewsets.ModelViewSet):
    serializer_class = WorkoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return WorkoutDetailSerializer
        return WorkoutSerializer

    @action(detail=False, methods=['get'])
    def summary(self, request):
        period = request.query_params.get('period', 'weekly')
        
        # Calculate date range
        today = timezone.now().date()
        if period == 'weekly':
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
            period_name = f"Week of {start_date.strftime('%Y-%m-%d')}"
        elif period == 'monthly':
            start_date = today.replace(day=1)
            if today.month == 12:
                end_date = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end_date = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            period_name = f"Month of {start_date.strftime('%Y-%m')}"
        else:
            return Response({"error": "Invalid period. Use 'weekly' or 'monthly'."}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        # Get workouts in the period
        workouts = Workout.objects.filter(
            user=request.user,
            date__range=[start_date, end_date]
        )
        
        # Aggregate data
        total_workouts = workouts.count()
        total_duration = workouts.aggregate(total=Sum('duration'))['total'] or 0
        
        # Count by type
        workout_types = {}
        type_counts = workouts.values('type').annotate(count=Count('id'))
        for item in type_counts:
            workout_types[item['type']] = item['count']
        
        data = {
            'total_workouts': total_workouts,
            'total_duration': total_duration,
            'workout_types': workout_types,
            'period': period_name
        }
        
        serializer = WorkoutSummarySerializer(data)
        return Response(serializer.data)


class ExerciseViewSet(viewsets.ModelViewSet):
    serializer_class = ExerciseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Filter exercises by workout and ensure workout belongs to current user
        workout_id = self.kwargs.get('workout_pk')
        return Exercise.objects.filter(workout_id=workout_id, workout__user=self.request.user)
    
    def perform_create(self, serializer):
        workout_id = self.kwargs.get('workout_pk')
        # Verify the workout belongs to the current user
        workout = generics.get_object_or_404(Workout, id=workout_id, user=self.request.user)
        serializer.save(workout=workout)
