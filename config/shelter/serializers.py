from rest_framework import serializers
from .models import Animal, Enclosure, Volunteer, Walk, AuditLog
from datetime import date, timedelta

class EnclosureSerializer(serializers.ModelSerializer):
    current_occupancy = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Enclosure
        fields = '__all__'


class AnimalSerializer(serializers.ModelSerializer):
    # Поле для ввода даты рождения
    birth_date = serializers.DateField(write_only=True, required=False)
    
    class Meta:
        model = Animal
        fields = ['id', 'name', 'species', 'age', 'birth_date', 'status', 'photo', 'enclosure']
        read_only_fields = ['age']

    def validate_photo(self, value):
        """Проверка размера фото (максимум 5 МБ)"""
        if value:
            limit = 5 * 1024 * 1024  # 5 МБ в байтах
            if value.size > limit:
                raise serializers.ValidationError(
                    f"Размер файла не должен превышать 5 МБ. Ваш файл весит {value.size / (1024 * 1024):.1f} МБ."
                )
        return value

    def validate(self, data):
        # 1. Конвертация даты рождения в возраст (в месяцах)
        birth_date = data.pop('birth_date', None)
        if birth_date:
            today = date.today()
            if birth_date > today:
                raise serializers.ValidationError({"birth_date": "Дата рождения не может быть в будущем."})
            
            # Вычисляем возраст в месяцах
            age_months = (today.year - birth_date.year) * 12 + (today.month - birth_date.month)
            if today.day < birth_date.day:
                age_months -= 1
            
            if age_months < 1:
                raise serializers.ValidationError({"birth_date": "Животное не может быть младше 1 месяца."})
            if age_months > 240:
                raise serializers.ValidationError({"birth_date": "Животное не может быть старше 20 лет (240 мес)."})
            
            data['age'] = age_months

        # 2. Валидация размещения (бизнес-логика)
        enclosure = data.get('enclosure')
        species = data.get('species')
        status = data.get('status')

        if enclosure:
            # Проверка переполнения (если создаём новое или меняем вольер)
            current_animals = enclosure.animals.exclude(pk=self.instance.pk if self.instance else None).count()
            if current_animals >= enclosure.capacity:
                raise serializers.ValidationError({"enclosure": "Вольер переполнен."})

            # Проверка вида
            if enclosure.type == 'dog' and species != 'dog':
                raise serializers.ValidationError({"enclosure": "Кошку нельзя селить в собачий вольер."})
            if enclosure.type == 'cat' and species != 'cat':
                raise serializers.ValidationError({"enclosure": "Собаку нельзя селить в кошачий вольер."})

            # Проверка статуса
            if status == 'sick' and enclosure.type != 'quarantine':
                raise serializers.ValidationError({"enclosure": "Больное животное можно разместить только в карантинном вольере."})
            if status != 'sick' and enclosure.type == 'quarantine':
                raise serializers.ValidationError({"enclosure": "В карантинном вольере могут находиться только больные животные."})

        return data


class VolunteerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Volunteer
        fields = '__all__'


class WalkSerializer(serializers.ModelSerializer):
    animal_name = serializers.CharField(source='animal.name', read_only=True)
    volunteer_name = serializers.CharField(source='volunteer.first_name', read_only=True)

    class Meta:
        model = Walk
        fields = ['id', 'animal', 'animal_name', 'volunteer', 'volunteer_name', 'walk_date', 'duration_minutes']


class AuditLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = AuditLog
        fields = ['id', 'user_name', 'action', 'object_type', 'object_id', 'timestamp']