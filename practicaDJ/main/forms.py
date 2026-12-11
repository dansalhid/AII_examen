from django import forms
from main.models import Genero, Pelicula

class PeliculaForm(forms.Form):
    titulo = forms.CharField(label='Titulo de la pelicula')

class UserForm(forms.Form):
    id = forms.CharField(label='User ID')

class GeneroForm(forms.Form):
    genero = forms.ModelChoiceField(
        queryset=Genero.objects.all(),
        label='Género',
        empty_label='Selecciona un género'
    )