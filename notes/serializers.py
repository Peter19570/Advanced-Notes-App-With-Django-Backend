from rest_framework import serializers
from .models import Note


class NoteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Note
        fields = ["title", "content"]
        read_only_field = ["user", "created_at", "updated_at", "deleted_at"]

    # create object with the validated data
    def create(self, validated_data):
        return Note.objects.create(**validated_data)
