from rest_framework import serializers
from django.db.models import Avg, Max
from .models import Workout, Exercise


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ['id', 'name', 'muscle_group', 'sets', 'reps', 'weight', 'notes', 'created_at', 'updated_at']
        
    def validate(self, data):
        """
        Validate exercise data to ensure reps and sets are positive
        """
        if data.get('sets', 0) <= 0:
            raise serializers.ValidationError("Sets must be a positive number")
        if data.get('reps', 0) <= 0:
            raise serializers.ValidationError("Reps must be a positive number")
        return data


class WorkoutSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(many=True, read_only=True)
    exercise_data = serializers.ListField(
        child=serializers.DictField(),
        write_only=True,
        required=False
    )
    total_exercises = serializers.SerializerMethodField()
    
    class Meta:
        model = Workout
        fields = ['id', 'title', 'description', 'duration', 'date', 'type', 
                 'exercises', 'exercise_data', 'total_exercises', 'created_at', 'updated_at']
        read_only_fields = ['user']
    
    def get_total_exercises(self, obj):
        return obj.exercises.count()
    
    def create(self, validated_data):
        # Extract exercise data if present
        exercise_data = validated_data.pop('exercise_data', [])
        
        # Automatically set the user from the request
        validated_data['user'] = self.context['request'].user
        
        # Create the workout
        workout = Workout.objects.create(**validated_data)
        
        # Create exercises if provided
        for exercise in exercise_data:
            Exercise.objects.create(workout=workout, **exercise)
            
        return workout
        
    def update(self, instance, validated_data):
        # Extract exercise data if present
        exercise_data = validated_data.pop('exercise_data', [])
        
        # Update the workout instance
        instance = super().update(instance, validated_data)
        
        # Create new exercises if provided
        for exercise in exercise_data:
            Exercise.objects.create(workout=instance, **exercise)
            
        return instance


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
    avg_duration = serializers.FloatField(required=False)
    most_trained_muscle = serializers.CharField(required=False)
    streak_days = serializers.IntegerField(required=False)
    
    
class ProgressSerializer(serializers.Serializer):
    exercise_name = serializers.CharField()
    max_weight = serializers.FloatField()
    avg_weight = serializers.FloatField()
    weight_progression = serializers.ListField(child=serializers.FloatField())
    dates = serializers.ListField(child=serializers.DateField())
    
    
class WorkoutCalendarSerializer(serializers.Serializer):
    date = serializers.DateField()
    workout_count = serializers.IntegerField()
    total_duration = serializers.IntegerField()
    workout_types = serializers.ListField(child=serializers.CharField())
    
    
class UserStatsSerializer(serializers.Serializer):
    total_workouts = serializers.IntegerField()
    total_exercises = serializers.IntegerField()
    favorite_workout_type = serializers.CharField()
    favorite_exercise = serializers.CharField()
    total_workout_time = serializers.IntegerField()
    avg_workout_time = serializers.FloatField()
    consistency_score = serializers.FloatField()
    longest_streak = serializers.IntegerField()
    current_streak = serializers.IntegerField()
