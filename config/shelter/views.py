from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.decorators import action
from django.db.models import Count, Sum, F, FloatField, ExpressionWrapper, Q
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from .models import Animal, Enclosure, Volunteer, Walk, AuditLog
from .serializers import *

class AnimalViewSet(viewsets.ModelViewSet):
    queryset = Animal.objects.all().select_related('enclosure')
    serializer_class = AnimalSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(species__icontains=search) |
                Q(status__icontains=search)
            )
        return queryset

class EnclosureViewSet(viewsets.ModelViewSet):
    queryset = Enclosure.objects.all()
    serializer_class = EnclosureSerializer
    permission_classes = [AllowAny]

class VolunteerViewSet(viewsets.ModelViewSet):
    queryset = Volunteer.objects.all()
    serializer_class = VolunteerSerializer
    permission_classes = [AllowAny]

    @action(detail=False, methods=['get'], url_path='rating')
    def rating(self, request):
        thirty_days_ago = timezone.now() - timedelta(days=30)
        
        volunteers = Volunteer.objects.annotate(
            walks_count=Count('walks', filter=Q(walks__walk_date__gte=thirty_days_ago)),
            total_minutes=Sum('walks__duration_minutes', filter=Q(walks__walk_date__gte=thirty_days_ago))
        ).annotate(
            rating=ExpressionWrapper(
                F('walks_count') * 2.0 + F('total_minutes') / 100.0,
                output_field=FloatField()
            )
        ).order_by('-rating')

        data = [
            {
                'id': v.id,
                'first_name': v.first_name,
                'last_name': v.last_name,
                'phone': v.phone,
                'walks_count': v.walks_count or 0,
                'total_minutes': v.total_minutes or 0,
                'rating': round(v.rating or 0, 2)
            } for v in volunteers
        ]
        return Response(data)

class WalkViewSet(viewsets.ModelViewSet):
    queryset = Walk.objects.all()
    serializer_class = WalkSerializer
    permission_classes = [AllowAny]

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all().order_by('-timestamp')
    serializer_class = AuditLogSerializer
    permission_classes = [AllowAny]

class StatsViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    def list(self, request):
        return Response({
            'total_animals': Animal.objects.count(),
            'total_enclosures': Enclosure.objects.count(),
            'total_volunteers': Volunteer.objects.count(),
            'sick_animals': Animal.objects.filter(status='sick').count(),
            'looking_for_home': Animal.objects.filter(status='looking').count(),
            'full_enclosures': Enclosure.objects.annotate(num=Count('animals')).filter(num__gte=F('capacity')).count()
        })

# НОВЫЙ КЛАСС ДЛЯ РЕГИСТРАЦИИ
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({"error": "Введите логин и пароль"}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username=username).exists():
            return Response({"error": "Пользователь с таким логином уже существует"}, status=status.HTTP_400_BAD_REQUEST)
        
        user = User.objects.create_user(username=username, password=password)
        return Response({"message": "Пользователь успешно создан"}, status=status.HTTP_201_CREATED)