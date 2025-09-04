from django.db import models


class TemplateExercise(models.Model):
    """Exercises that are part of a workout template"""
    MUSCLE_GROUPS = Exercise.MUSCLE_GROUPS
    
    template = models.ForeignKey(WorkoutTemplate, on_delete=models.CASCADE, related_name='template_exercises')
    name = models.CharField(max_length=100)
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUPS, default='other')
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
