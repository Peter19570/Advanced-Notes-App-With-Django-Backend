from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .serializers import NoteSerializer
from .models import Note


class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ["title", "content"] # SearchFilter
    filterset_fields = ["status"] # DjangoBackendFilter
    ordering_fields = ["created_at", "title"] # OrderingFilter

    # returns all notes to logged in user
    def get_queryset(self):
        return Note.objects.filter(user=self.request.user, deleted_at__isnull=True)

    # method that marks data as deleted
    def perform_destroy(self, instance):
        instance.deleted_at = timezone.now()
        instance.save()

    # pass user object(django strips id) to the json data
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    # dynamic endpoints for getting notes with particular status
    def _get_by_status(self, status_value):
        notes = Note.objects.filter(status=status_value)
        serializer = self.get_serializer(notes, many=True)
        return Response(serializer.data)

    @action(detail=False)
    def drafts(self, request):
        return self._get_by_status("DRAFT")

    @action(detail=False)
    def archives(self, request):
        return self._get_by_status("ARCHIVED")

    @action(detail=False)
    def saves(self, request):
        return self._get_by_status("SAVED")

    # dynamic endpoint for changing note status
    @action(detail=True, methods=["post"])
    def draft(self, request, pk=None):
        note = self.get_object()
        note.status = "DRAFT"
        note.save()
        serializer = NoteSerializer(note)
        return Response({"msg": "Note drafted", "notes": serializer.data})

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        note = self.get_object()
        note.status = "ARCHIVED"
        note.save()
        serializer = self.get_serializer(note)
        return Response({"msg": "Note archived", "notes": serializer.data})

    @action(detail=True, methods=["post"])
    def save(self, request, pk=None):
        note = self.get_object()
        note.status = "SAVED"
        note.save()
        serializer = self.get_serializer(note)
        return Response({"msg": "Note saved", "notes": serializer.data})
