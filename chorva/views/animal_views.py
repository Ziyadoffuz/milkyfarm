# chorva/views/animal_views.py

from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend

from chorva.models import (
    Animal, AnimalGroup, WeightRecord, FeedingRecord, BreedingRecord,
    HealthRecord, MilkYield, CalvingRecord
)
from chorva.serializers import (
    AnimalSerializer, AnimalGroupSerializer, WeightRecordSerializer, FeedingRecordSerializer,
    BreedingRecordSerializer, HealthRecordSerializer, MilkYieldSerializer, CalvingRecordSerializer
)

class AnimalViewSet(viewsets.ModelViewSet):
    queryset = Animal.objects.all().order_by('-birth_date')
    serializer_class = AnimalSerializer
    lookup_field = 'tag_number'
    filter_backends = [SearchFilter, DjangoFilterBackend]
    search_fields = ['tag_number', 'name', 'breed']
    filterset_fields = ['status', 'gender', 'groups', 'is_active']

class AnimalGroupViewSet(viewsets.ModelViewSet):
    queryset = AnimalGroup.objects.all()
    serializer_class = AnimalGroupSerializer

class WeightRecordViewSet(viewsets.ModelViewSet):
    queryset = WeightRecord.objects.all()
    serializer_class = WeightRecordSerializer
    filterset_fields = ['animal']

class FeedingRecordViewSet(viewsets.ModelViewSet):
    queryset = FeedingRecord.objects.all()
    serializer_class = FeedingRecordSerializer
    filterset_fields = ['animal']

class BreedingRecordViewSet(viewsets.ModelViewSet):
    queryset = BreedingRecord.objects.all()
    serializer_class = BreedingRecordSerializer
    filterset_fields = ['cow', 'bull']

class HealthRecordViewSet(viewsets.ModelViewSet):
    queryset = HealthRecord.objects.all()
    serializer_class = HealthRecordSerializer
    filterset_fields = ['animal', 'event_type']

class MilkYieldViewSet(viewsets.ModelViewSet):
    queryset = MilkYield.objects.all()
    serializer_class = MilkYieldSerializer
    filterset_fields = ['cow', 'customer']

class CalvingRecordViewSet(viewsets.ModelViewSet):
    queryset = CalvingRecord.objects.all()
    serializer_class = CalvingRecordSerializer
    filterset_fields = ['cow']
