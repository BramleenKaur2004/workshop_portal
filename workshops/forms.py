from django import forms
from django.utils import timezone
from .models import Workshop

class WorkshopForm(forms.ModelForm):
    """
    Form for proposing or modifying departmental workshops, colloquia, and seminars.
    Includes explicit HTML5 validation attributes and server-side clean() checks.
    """
    class Meta:
        model = Workshop
        fields = [
            'title',
            'speaker_name',
            'speaker_email',
            'session_date',
            'start_time',
            'end_time',
            'venue',
            'seat_limit',
            'description',
            'status',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Advances in Federated Learning & Privacy',
                'required': 'required',
                'maxlength': '200',
            }),
            'speaker_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Prof. Yoshua Bengio',
                'required': 'required',
                'maxlength': '150',
            }),
            'speaker_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'speaker@institution.edu',
                'required': 'required',
            }),
            'session_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'required': 'required',
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'required': 'required',
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
                'required': 'required',
            }),
            'venue': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Turing Hall Room 302 / Virtual Hybrid',
                'required': 'required',
                'maxlength': '200',
            }),
            'seat_limit': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '500',
                'placeholder': 'e.g., 60',
                'required': 'required',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Provide abstract, target postgraduate cohort, prerequisites, and key topics...',
                'required': 'required',
            }),
            'status': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

        # Set min date attribute for client-side hint
        today_str = timezone.localdate().isoformat()
        self.fields['session_date'].widget.attrs['min'] = today_str

        # Non-staff users cannot change review status
        if not (self.user and self.user.is_staff):
            if 'status' in self.fields:
                self.fields.pop('status')

    def clean(self):
        cleaned_data = super().clean()
        # Model's clean() method will run during instance validation,
        # but running model validation here attaches errors to form fields cleanly.
        instance = Workshop(**{k: v for k, v in cleaned_data.items() if k in [f.name for f in Workshop._meta.fields]})
        if self.instance and self.instance.pk:
            instance.pk = self.instance.pk
            instance.created_by = self.instance.created_by
        elif self.user:
            instance.created_by = self.user

        try:
            instance.clean()
        except forms.ValidationError as e:
            if hasattr(e, 'message_dict'):
                for field, error_list in e.message_dict.items():
                    if field == '__all__':
                        self.add_error(None, error_list)
                    elif field in self.fields:
                        for err in error_list:
                            self.add_error(field, err)
                    else:
                        self.add_error(None, error_list)
            else:
                self.add_error(None, e.messages)

        return cleaned_data
