from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Workout(models.Model):
    WORKOUT_TYPES = (
        ('cardio', 'Cardio'),
        ('strength', 'Strength'),
        ('flexibility', 'Flexibility'),
        ('balance', 'Balance'),
        ('sports', 'Sports'),
        ('hiit', 'HIIT'),
        ('crossfit', 'CrossFit'),
        ('yoga', 'Yoga'),
        ('pilates', 'Pilates'),
        ('other', 'Other'),
    )
    
    DIFFICULTY_LEVELS = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workouts')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    duration = models.IntegerField(help_text="Duration in minutes")
    date = models.DateField()
    type = models.CharField(max_length=20, choices=WORKOUT_TYPES, default='other')
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, default='intermediate')
    calories_burned = models.PositiveIntegerField(null=True, blank=True, help_text="Estimated calories burned")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], null=True, blank=True, help_text="User rating from 1-5")
    is_public = models.BooleanField(default=False, help_text="Make this workout visible to other users")
    location = models.CharField(max_length=100, blank=True, help_text="Where the workout took place")
    mood_before = models.CharField(max_length=50, blank=True, help_text="How you felt before the workout")
    mood_after = models.CharField(max_length=50, blank=True, help_text="How you felt after the workout")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.date}"

    class Meta:
        ordering = ['-date']


class Exercise(models.Model):
    MUSCLE_GROUPS = (
        ('chest', 'Chest'),
        ('back', 'Back'),
        ('arms', 'Arms'),
        ('shoulders', 'Shoulders'),
        ('legs', 'Legs'),
        ('core', 'Core'),
        ('full_body', 'Full Body'),
        ('other', 'Other'),
    )

    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name='exercises')
    name = models.CharField(max_length=100)
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUPS, default='other')
    sets = models.IntegerField(default=3)
    reps = models.IntegerField(default=10)
    weight = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True, help_text="Weight in kg")
    rest_time = models.PositiveIntegerField(blank=True, null=True, help_text="Rest time between sets in seconds")
    duration = models.PositiveIntegerField(blank=True, null=True, help_text="Duration in seconds (for timed exercises)")
    distance = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True, help_text="Distance in km (for cardio)")
    difficulty_rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)], null=True, blank=True)
    is_personal_record = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.muscle_group}"
        
        
class FitnessGoal(models.Model):
    GOAL_TYPES = (
        ('weight_loss', 'Weight Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('endurance', 'Endurance'),
        ('strength', 'Strength'),
        ('flexibility', 'Flexibility'),
        ('health', 'General Health'),
        ('other', 'Other'),
    )
    
    GOAL_STATUS = (
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fitness_goals')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPES)
    target_date = models.DateField(null=True, blank=True)
    target_value = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, 
                                       help_text="Target value (e.g., weight in kg, run distance in km)")
    current_value = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    start_value = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=GOAL_STATUS, default='not_started')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s goal: {self.title}"
    
    def progress_percentage(self):
        """Calculate the percentage of progress towards the goal"""
        if not all([self.start_value, self.current_value, self.target_value]):
            return 0
            
        total_change = self.target_value - self.start_value
        current_change = self.current_value - self.start_value
        
        if total_change == 0:
            return 100 if self.current_value >= self.target_value else 0
            
        progress = (current_change / total_change) * 100
        
        # Cap progress between 0-100%
        return max(0, min(100, progress))


class WorkoutTemplate(models.Model):
    """Pre-defined workout templates that can be reused"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_templates')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    type = models.CharField(max_length=20, choices=Workout.WORKOUT_TYPES, default='other')
    difficulty = models.CharField(max_length=20, choices=Workout.DIFFICULTY_LEVELS, default='intermediate')
    estimated_duration = models.IntegerField(help_text="Estimated duration in minutes")
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
        
    def create_workout(self, user, date=None):
        """Create a workout from this template"""
        if date is None:
            date = timezone.now().date()
            
        # Create the workout
        workout = Workout.objects.create(
            user=user,
            title=self.title,
            description=self.description,
            duration=self.estimated_duration,
            date=date,
            type=self.type,
            difficulty=self.difficulty
        )
        
        # Get exercise templates and create exercises
        for template_exercise in self.template_exercises.all():
            Exercise.objects.create(
                workout=workout,
                name=template_exercise.name,
                muscle_group=template_exercise.muscle_group,
                sets=template_exercise.sets,
                reps=template_exercise.reps,
                weight=template_exercise.weight,
                rest_time=template_exercise.rest_time,
                notes=template_exercise.notes
            )
            
        return workout


class TemplateExercise(models.Model):
    """Exercises that are part of a workout template"""
    
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.CASCADE, related_name='template_exercises')
    name = models.CharField(max_length=100)
    muscle_group = models.CharField(max_length=20, choices=Exercise.MUSCLE_GROUPS, default='other')
    sets = models.IntegerField(default=3)
    reps = models.IntegerField(default=10)
    weight = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True, help_text="Weight in kg")
    rest_time = models.PositiveIntegerField(blank=True, null=True, help_text="Rest time between sets in seconds")
    notes = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Order in the workout template")
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.name} ({self.template.title})"
