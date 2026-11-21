from rest_framework import serializers, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from common.serializers import StrictSerializer
from .models import Dialogue, DialogueLine


class LineSerializer(serializers.ModelSerializer):
    class Meta:
        model = DialogueLine
        fields = ["id", "speaker", "text_en", "text_uz", "order", "start_ms", "end_ms"]


class DialogueSerializer(serializers.ModelSerializer):
    lines = LineSerializer(many=True, read_only=True)

    class Meta:
        model = Dialogue
        fields = [
            "id",
            "title",
            "slug",
            "level",
            "language",
            "topics",
            "description",
            "cover",
            "audio",
            "video_url",
            "lines",
            "vocabulary",
        ]


class DialogueList(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = DialogueSerializer

    def get_queryset(self):
        q = (
            Dialogue.objects.filter(is_published=True)
            .prefetch_related("lines", "topics", "vocabulary")
            .order_by("id")
        )
        from rest_framework.exceptions import ValidationError

        for field in ["level", "language", "topics"]:
            value = self.request.query_params.get(
                "topic" if field == "topics" else field
            )
            if value:
                if field == "topics" and not value.isdigit():
                    raise ValidationError({"topic": "Mavzu ID raqamini kiriting."})
                q = q.filter(**{field: value})
        return q.distinct()


class DialogueDetail(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = DialogueSerializer
    queryset = Dialogue.objects.filter(is_published=True).prefetch_related(
        "lines", "topics", "vocabulary"
    )
