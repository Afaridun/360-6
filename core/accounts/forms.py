from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

User = get_user_model()


class RegistrationForm(forms.ModelForm):
    password1   = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2   = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model   = User
        # require only email and username from the user
        fields  = ('email', 'username')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام کاربری'}),
        }

    def clean_password2(self):
        p1      = self.cleaned_data.get('password1')
        p2      = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match')
        return p2

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise forms.ValidationError('نام کاربری اجباری است')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('این نام کاربری قبلا استفاده شده است')
        return username

    def save(self, commit=True):
        user    = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        # ensure username is set
        if not user.username:
            user.username = self.cleaned_data.get('username')
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    # allow either email or username
    username    = forms.CharField(label='Email or Username', widget=forms.TextInput(attrs={'class': 'form-control'}))
    password    = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
