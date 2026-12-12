from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date

class Enclosure(models.Model):
    TYPE_CHOICES = [
        ('dog', 'Собачий'),
        ('cat', 'Кошачий'),
        ('quarantine', 'Карантинный'),
    ]
    name = models.CharField(max_length=50)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    capacity = models.PositiveIntegerField()

    def current_occupancy(self):
        return self.animals.count()

    def is_full(self):
        return self.current_occupancy() >= self.capacity

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class Animal(models.Model):
    SPECIES_CHOICES = [('dog', 'Собака'), ('cat', 'Кошка')]
    STATUS_CHOICES = [
        ('looking', 'Ищет дом'),
        ('sick', 'Болен'),
        ('foster', 'На передержке'),
        ('adopted', 'Пристроен'),
    ]
    
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=10, choices=SPECIES_CHOICES)
    # Храним возраст в месяцах, как требует ТЗ
    age = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(240)],
        help_text="Возраст в месяцах (от 1 до 240)"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='looking')
    photo = models.ImageField(upload_to='animals/', blank=True, null=True)
    enclosure = models.ForeignKey(Enclosure, on_delete=models.SET_NULL, null=True, blank=True, related_name='animals')

    def clean(self):
        """Валидация бизнес-логики размещения (задача 1)"""
        if not self.enclosure:
            return

        # 1. Вольер переполнен
        if self.enclosure.is_full() and self.enclosure != self.pk_enclosure_previous():
            # Для упрощения: если животное новое или меняет вольер
            if self._state.adding or (self.pk and Animal.objects.get(pk=self.pk).enclosure_id != self.enclosure_id):
                raise ValidationError({"enclosure": "Вольер переполнен."})

        # 2. Несоответствие вида
        if self.enclosure.type == 'dog' and self.species != 'dog':
            raise ValidationError({"enclosure": "Кошку нельзя селить в собачий вольер."})
        if self.enclosure.type == 'cat' and self.species != 'cat':
            raise ValidationError({"enclosure": "Собаку нельзя селить в кошачий вольер."})

        # 3. Больное животное только в карантин
        if self.status == 'sick' and self.enclosure.type != 'quarantine':
            raise ValidationError({"enclosure": "Больное животное можно разместить только в карантинном вольере."})
        if self.status != 'sick' and self.enclosure.type == 'quarantine':
            raise ValidationError({"enclosure": "В карантинном вольере могут находиться только больные животные."})

    def pk_enclosure_previous(self):
        if self.pk:
            old = Animal.objects.filter(pk=self.pk).first()
            return old.enclosure if old else None
        return None

    def save(self, *args, **kwargs):
        self.full_clean() # Вызов валидации при сохранении
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Volunteer(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Walk(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='walks')
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE, related_name='walks')
    walk_date = models.DateTimeField(default=timezone.now)
    duration_minutes = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.volunteer} - {self.animal} ({self.walk_date})"


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    object_type = models.CharField(max_length=50)
    object_id = models.PositiveIntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.timestamp} - {self.action}"