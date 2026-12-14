from django import forms
from django.utils.safestring import mark_safe

from ..models import Tag


class HideListenTagWidget(forms.CheckboxSelectMultiple):
    def render(self, name, value, attrs=None, renderer=None):
        all_tags = Tag.objects.all()
        if value is None:
            value = []
        selected_pks = {int(v) for v in value if str(v).isdigit()}
        hidden_tags = [
            tag
            for tag in all_tags
            if tag.code in ["listen", "key"] and tag.pk in selected_pks
        ]
        visible_tags = [tag for tag in all_tags if tag.code not in ["listen", "key"]]

        self.choices = [(tag.pk, tag.name) for tag in visible_tags]
        visible_output = super().render(name, value, attrs, renderer)

        hidden_output = ""
        if hidden_tags:
            for tag in hidden_tags:
                hidden_output += (
                    f'<input type="hidden" name="{name}" value="{tag.pk}" />'
                )

        return mark_safe(visible_output + hidden_output)


class LinkToFrontendWidget(forms.Widget):
    def render(self, name, value, attrs=None, renderer=None):
        if value:
            return mark_safe(f'<a href="{value}" target="_blank">SHOW PAGE</a>')
        return mark_safe("")
