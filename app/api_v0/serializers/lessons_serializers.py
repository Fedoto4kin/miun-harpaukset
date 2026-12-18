from rest_framework import serializers

from lessons.models import Exercise, GrammarComment, Lesson, Module, Tag


def _speech_media_url(speech):
    """Relative /media/… URL so the SPA host (dev proxy / nginx) can serve audio."""
    if not speech or not speech.mp3:
        return None
    return speech.mp3.url


class LessonSerializer(serializers.ModelSerializer):
    speech = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id",
            "full_name",
            "number",
            "title",
            "description",
            "is_enabled",
            "slogan",
            "speech",
        ]

    def get_speech(self, obj):
        return _speech_media_url(obj.speech)


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "code", "name", "hint_russian", "hint_finnish"]


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ["id", "exercise_type", "data", "has_answers_check", "order"]


class GrammarCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrammarComment
        fields = ["id", "html_content", "lang"]
        read_only_fields = ["id"]


class ModuleSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    speech = serializers.SerializerMethodField()
    exercises = ExerciseSerializer(many=True, read_only=True)
    grammar_comment = GrammarCommentSerializer(read_only=True)

    class Meta:
        model = Module
        fields = [
            "id",
            "lesson",
            "html_content",
            "number",
            "tags",
            "speech",
            "exercises",
            "grammar_comment",
        ]

    def get_speech(self, obj):
        return _speech_media_url(obj.speech)
