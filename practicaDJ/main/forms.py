from django import forms

class PeliculaForm(forms.Form): 
    id = forms.CharField(label='Pelicula ID')