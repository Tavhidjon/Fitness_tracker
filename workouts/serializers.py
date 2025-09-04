from rest_framework import serializers
from .models import Workout, Exercise


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ['id', 'name', 'muscle_group', 'sets', 'reps', 'weight', 'notes', 'created_at', 'updated_at']


class WorkoutSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(many=True, read_only=True)
    
    class Meta:
        model = Workout
        fields = ['id', 'title', 'description', 'duration', 'date', 'type', 'exercises', 'created_at', 'updated_at']
        read_only_fields = ['user']
    
    def create(self, validated_data):
        # Automatically set the user from the request
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class WorkoutDetailSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(many=True, read_only=True)
    
    class Meta:
        model = Workout
        fields = ['id', 'user', 'title', 'description', 'duration', 'date', 'type', 'exercises', 'created_at', 'updated_at']
        read_only_fields = ['user']


class WorkoutSummarySerializer(serializers.Serializer):
    total_workouts = serializers.IntegerField()
    total_duration = serializers.IntegerField()
    workout_types = serializers.DictField(child=serializers.IntegerField())
    period = serializers.CharField()
