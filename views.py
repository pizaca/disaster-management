from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import (DisasterType, Checklist, EmergencyContact, RescueTeam,
                     UserProfile, EmergencyRequest, EmergencyAssign, Camp,
                     Notification, MissingPerson)


class DisasterTypeForm(forms.ModelForm):
    class Meta:
        model = DisasterType
        fields = ['name', 'description']


class ChecklistForm(forms.ModelForm):
    class Meta:
        model = Checklist
        fields = ['title', 'disaster_type']


class EmergencyContactForm(forms.ModelForm):
    class Meta:
        model = EmergencyContact
        fields = ['name', 'contact']


class RescueTeamForm(forms.ModelForm):
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput,
        help_text="Password for the login user (required when adding)"
    )

    class Meta:
        model = RescueTeam
        # only model fields, login is maintained automatically
        fields = ['name', 'email', 'phone', 'password']

    def clean(self):
        cleaned = super().clean()
        pwd = cleaned.get('password')
        if not self.instance.pk and not pwd:
            # creating a new team requires a password
            self.add_error('password', 'Password is required when creating a rescue team.')
        return cleaned

    def save(self, commit=True):
        team = super().save(commit=False)
        pwd = self.cleaned_data.get('password')
        if not team.pk:
            # new team: create a corresponding User using email as username
            uname = team.email or team.name.replace(' ', '').lower()
            # ensure uniqueness by appending random suffix if needed
            base = uname
            counter = 1
            while User.objects.filter(username=uname).exists():
                uname = f"{base}{counter}"
                counter += 1
            user = User.objects.create_user(username=uname, email=team.email, password=pwd)
            team.login = user
        else:
            # existing team: optionally update password
            if pwd:
                team.login.set_password(pwd)
                if commit:
                    team.login.save()
        if commit:
            team.save()
        return team


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['name', 'email', 'phone', 'pin', 'post', 'place']


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=True)
    pin = forms.CharField(max_length=20, required=True)
    post = forms.CharField(max_length=100, required=True)
    place = forms.CharField(max_length=100, required=True)

    class Meta:
        model = User
        # only include actual User model fields here; profile fields handled separately
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        # save User object first
        user = super().save(commit=commit)
        user.email = self.cleaned_data.get('email')
        if commit:
            user.save()
        return user


class EmergencyRequestForm(forms.ModelForm):
    class Meta:
        model = EmergencyRequest
        fields = ['date', 'place_name', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 4, 'cols': 40}),
        }


class EmergencyAssignForm(forms.ModelForm):
    class Meta:
        model = EmergencyAssign
        fields = ['emergency_request', 'rescue_team']


class CampForm(forms.ModelForm):
    class Meta:
        model = Camp
        fields = ['name', 'placename', 'opening_date', 'contact']


class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['date', 'title', 'content']


class MissingPersonForm(forms.ModelForm):
    # override fields to adjust widgets and types without touching model
    missing_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    gender = forms.ChoiceField(
        choices=[('male', 'Male'), ('female', 'Female'), ('others', 'Others')],
        widget=forms.RadioSelect
    )
    image = forms.FileField(required=False)

    class Meta:
        model = MissingPerson
        fields = ['missing_date', 'name', 'age', 'gender', 'image', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 3}),
        }
