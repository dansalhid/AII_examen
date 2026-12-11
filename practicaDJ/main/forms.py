from django import forms
from main.models import Pelicula

class PeliculaForm(forms.Form):
    titulo = forms.CharField(label='Titulo de la pelicula')

class UserForm(forms.Form):
    id = forms.CharField(label='User ID')

class ConfirmacionForm(forms.Form):
    confirmar = forms.BooleanField(
        label='Confirmar carga de la base de datos'
    )

class GeneroForm(forms.Form):
    genero = forms.ChoiceField(label='Genero')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        generos = set()
        for valor in Pelicula.objects.values_list('generos', flat=True):
            generos.update(g.strip() for g in valor.split(',') if g.strip())
        self.fields['genero'].choices = [(g, g) for g in sorted(generos)]