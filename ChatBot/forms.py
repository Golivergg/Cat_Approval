import re
from hashlib import sha256

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import BaseUserCreationForm
from django.db.models import Q
from django.utils.translation import gettext_lazy as _


User = get_user_model()
EMAIL_EM_USO = _('Já existe uma conta com este e-mail.')


class LoginForm(forms.Form):
    email = forms.EmailField(label=_('E-mail'), max_length=254, widget=forms.EmailInput(
        attrs={'autocomplete': 'email', 'autofocus': True},
    ))
    senha = forms.CharField(label=_('Senha'), strip=False, widget=forms.PasswordInput(
        attrs={'autocomplete': 'current-password'},
    ))

    def __init__(self, *args, request, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.usuario = None

    def clean(self):
        dados = super().clean()
        email = dados.get('email')
        senha = dados.get('senha')
        if not email or not senha:
            return dados

        nomes = list(User.objects.filter(email__iexact=email).values_list('username', flat=True)[:2])
        if len(nomes) == 1:
            self.usuario = authenticate(self.request, username=nomes[0], password=senha)
        else:
            User().set_password(senha)

        if self.usuario is None:
            raise forms.ValidationError(_('E-mail ou senha incorretos.'))
        return dados


class RegistroForm(BaseUserCreationForm):
    nome = forms.CharField(label=_('Nome completo'), max_length=150, widget=forms.TextInput(
        attrs={'autocomplete': 'name', 'autofocus': True},
    ))
    email = forms.EmailField(label=_('E-mail'), max_length=254, widget=forms.EmailInput(
        attrs={'autocomplete': 'email'},
    ))
    password1 = forms.CharField(label=_('Senha'), strip=False, widget=forms.PasswordInput(
        attrs={'autocomplete': 'new-password'},
    ))
    password2 = forms.CharField(label=_('Confirmar senha'), strip=False, widget=forms.PasswordInput(
        attrs={'autocomplete': 'new-password'},
    ))

    class Meta(BaseUserCreationForm.Meta):
        model = User
        fields = ('nome', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        nome_usuario = self._nome_usuario(email)
        if User.objects.filter(Q(email__iexact=email) | Q(username__iexact=nome_usuario)).exists():
            raise forms.ValidationError(EMAIL_EM_USO)
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.username = self._nome_usuario(usuario.email)
        usuario.first_name, _, usuario.last_name = self.cleaned_data['nome'].partition(' ')
        if commit:
            usuario.save()
        return usuario

    @staticmethod
    def _nome_usuario(email):
        if len(email) <= 150 and re.fullmatch(r'[\w.@+-]+', email):
            return email
        return 'conta-' + sha256(email.encode('utf-8')).hexdigest()
