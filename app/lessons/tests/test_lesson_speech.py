from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from lessons.admin.widgets import HideListenTagWidget
from lessons.models import LessonSpeech, Tag


class LessonSpeechCodeTests(SimpleTestCase):
    def test_valid_codes(self):
        for code in ("1.0", "1.1", "12.34", "0.0"):
            speech = LessonSpeech(code=code)
            speech.clean()

    def test_invalid_codes(self):
        for code in ("1", "1.", ".1", "1.2.3", "a.b", "1-2", " 1.0"):
            speech = LessonSpeech(code=code)
            with self.assertRaises(ValidationError, msg=code) as ctx:
                speech.clean()
            self.assertIn("code", ctx.exception.message_dict)

    def test_empty_code_allowed(self):
        for code in (None, ""):
            speech = LessonSpeech(code=code)
            speech.clean()


class HideListenTagWidgetTests(SimpleTestCase):
    def test_preserves_hidden_listen_and_key_for_int_and_str_values(self):
        tags = [
            Tag(id=7, code="task", name="Annanda"),
            Tag(id=13, code="listen", name="Kuundele"),
            Tag(id=15, code="key", name="Avuan"),
        ]
        widget = HideListenTagWidget()
        with patch("lessons.admin.widgets.Tag.objects.all", return_value=tags):
            html_int = widget.render("tags", [7, 13, 15])
            html_str = widget.render("tags", ["7", "13", "15"])

        for html in (html_int, html_str):
            self.assertIn('<input type="hidden" name="tags" value="13" />', html)
            self.assertIn('<input type="hidden" name="tags" value="15" />', html)
            self.assertIn("Annanda", html)
            self.assertNotIn("Kuundele", html)
