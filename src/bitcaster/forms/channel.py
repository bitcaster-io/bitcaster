from typing import Any

from django import forms

from bitcaster.models import Channel, Organization

from .mixins import Scoped2FormMixin
from .unfold import UnfoldAdminSelect2Widget


class ChannelBaseForm(forms.ModelForm["Channel"]):
    class Meta:
        model = Channel
        fields = ("organization", "project", "name", "dispatcher", "active")


class ChannelChangeForm(Scoped2FormMixin[Channel], ChannelBaseForm):
    organization = forms.ModelChoiceField(queryset=Organization.objects.local(), widget=UnfoldAdminSelect2Widget)

    class Meta:
        model = Channel
        fields = ("organization", "project", "name", "dispatcher", "active")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if not self.instance.pk and "project" in self.fields:
            self.fields["project"].required = True

    def clean(self) -> dict[str, Any]:
        cleaned_data = super().clean()
        project = self.cleaned_data.get("project")
        organization = self.cleaned_data.get("organization")
        if organization and project and organization.pk != project.organization.pk:
            self.add_error("project", "Project does not belong selected organization.")

        return cleaned_data  # type: ignore[return-value]