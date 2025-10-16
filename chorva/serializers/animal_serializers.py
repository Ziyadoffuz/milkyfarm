# chorva/serializers/animal_serializers.py

from rest_framework import serializers
from chorva.models import (
    Animal, AnimalGroup, WeightRecord, FeedingRecord, BreedingRecord,
    HealthRecord, MilkYield, CalvingRecord
)

class AnimalGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalGroup
        fields = ['id', 'name', 'description']

class AnimalSerializer(serializers.ModelSerializer):
    groups = AnimalGroupSerializer(many=True, read_only=True)
    group_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=AnimalGroup.objects.all(), source='groups',
        write_only=True, required=False,
    )
    class Meta:
        model = Animal
        fields = [
            'id', 'tag_number', 'name', 'breed', 'birth_date', 'gender',
            'status', 'entry_type', 'notes', 'is_active', 'groups', 'group_ids'
        ]

    def create(self, validated_data):
        groups_data = validated_data.pop('groups', [])
        animal = Animal.objects.create(**validated_data)
        if groups_data:
            animal.groups.set(groups_data)
        return animal

    def update(self, instance, validated_data):
        groups_data = validated_data.pop('groups', None)
        instance = super().update(instance, validated_data)
        if groups_data is not None:
            instance.groups.set(groups_data)
        return instance

class WeightRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeightRecord
        fields = '__all__'

class FeedingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeedingRecord
        fields = '__all__'

class BreedingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = BreedingRecord
        fields = '__all__'

class HealthRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthRecord
        fields = '__all__'

class MilkYieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = MilkYield
        fields = '__all__'

class CalvingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalvingRecord
        fields = '__all__'
