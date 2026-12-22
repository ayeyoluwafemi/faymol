from django import forms

from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    # Honeypot: hidden from people with CSS, but naive bots fill it in.
    website = forms.CharField(required=False, label='Leave this field empty')

    class Meta:
        model = Enquiry
        fields = ('name', 'email', 'organisation', 'project_type', 'message')
        labels = {
            'name': 'Your name',
            'email': 'Email',
            'organisation': 'Company or organisation (optional)',
            'project_type': 'What would you like to build?',
            'message': 'Tell me about the problem',
        }
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'organisation': forms.TextInput(attrs={'autocomplete': 'organization'}),
            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'What you are trying to solve, who it is for, and any timeline or budget you have in mind.',
            }),
        }

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 20:
            raise forms.ValidationError('Please add a little more detail (at least 20 characters).')
        if len(message) > 5000:
            raise forms.ValidationError('Please keep your message under 5,000 characters.')
        return message

    def is_bot(self):
        return bool(self.data.get('website'))
