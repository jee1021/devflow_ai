from rest_framework import serializers

from apps.devflow_ai.product.models import SlackProductCode


class SlackProductCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlackProductCode
        fields = '__all__'

