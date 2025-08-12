"""Serializers for Drivers app."""

from rest_framework import serializers
from .models import Driver


class DriverSerializer(serializers.ModelSerializer):
    """Serializer for Driver model."""

    class Meta:
        model = Driver
        fields = "__all__"
        read_only_fields = ()
