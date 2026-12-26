from django import forms
from django.utils.translation import gettext_lazy as _l

from apps.core.uploads import ACCEPT, clean_photo

from .models import EventCandidate, News, NewsCategory


def _datetime_input():
    return forms.DateTimeInput(
        attrs={"class": "form-control", "type": "datetime-local"},
        format="%Y-%m-%dT%H:%M",
    )


class NewsForm(forms.ModelForm):
    """Form for creating and editing news/events"""

    class Meta:
        model = News
        fields = [
            # Core Content
            "title",
            "category",
            "excerpt",
            "content",
            # Media
            "featured_image",
            "image_caption",
            # Event Details (conditional)
            "event_date",
            "event_end_date",
            "event_location",
            # Publishing Options
            "status",
            "is_featured",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": _l("Digite o título do evento"),
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 10,
                    "placeholder": _l("Conteúdo completo..."),
                }
            ),
            "excerpt": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": _l("Resumo curto (até 300 caracteres)"),
                    "maxlength": 300,
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "featured_image": forms.FileInput(
                attrs={"class": "form-control", "accept": ACCEPT}
            ),
            "image_caption": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": _l("Legenda da imagem (opcional)"),
                }
            ),
            "event_date": _datetime_input(),
            "event_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": _l("Local do evento (opcional)"),
                }
            ),
            "event_end_date": _datetime_input(),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "title": _l("Título"),
            "category": "Categoria",
            "excerpt": "Resumo",
            "content": "Conteúdo",
            "featured_image": "Imagem Destacada",
            "image_caption": "Legenda da Imagem",
            "event_date": "Data do Evento",
            "event_end_date": "Data Final do Evento",
            "event_location": "Local do Evento",
            "status": "Status",
            "is_featured": "Destacar",
        }
        help_texts = {
            "category": "Escolha 'Evento' se for um evento com data específica",
            "excerpt": "Deixe em branco para gerar automaticamente do conteúdo",
            "event_date": "Obrigatório apenas para eventos",
            "event_location": "Obrigatório apenas para eventos",
            "status": "A data de publicação será definida automaticamente ao publicar",
            "is_featured": "Marque para destacar este evento na página inicial",
        }

    def clean_featured_image(self):
        return clean_photo(self.cleaned_data["featured_image"])

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        event_date = cleaned_data.get("event_date")
        event_end_date = cleaned_data.get("event_end_date")
        event_location = cleaned_data.get("event_location")

        # Validate event-specific fields if category is Event
        if category and category.name == NewsCategory.EVENT:
            if not event_date:
                self.add_error(
                    "event_date", _l("Data do evento é obrigatória para eventos.")
                )
            if not event_location:
                self.add_error(
                    "event_location", _l("Local do evento é obrigatório para eventos.")
                )

        # Event end date must not be before its start date
        if event_date and event_end_date and event_end_date < event_date:
            self.add_error(
                "event_end_date",
                _l("A data final do evento não pode ser anterior à data de início."),
            )

        return cleaned_data


class EventCandidateForm(forms.ModelForm):
    """Revisão dos dados extraídos antes de publicar o evento"""

    class Meta:
        model = EventCandidate
        fields = ["title", "summary", "event_date", "event_end_date", "event_location"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "summary": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "event_date": _datetime_input(),
            "event_end_date": _datetime_input(),
            "event_location": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": _l("Ex.: Praça Orlando de Barros Pimentel, Centro"),
                }
            ),
        }
        labels = {
            "title": _l("Título"),
            "summary": "Descrição",
            "event_date": "Início",
            "event_end_date": "Término (opcional)",
            "event_location": "Local",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["event_date"].required = True
        self.fields["event_location"].required = True

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("event_date"), cleaned.get("event_end_date")
        if start and end and end <= start:
            self.add_error("event_end_date", _l("O término deve ser depois do início."))
        return cleaned
