from django import forms

class PeliculaForm(forms.Form): 
    id = forms.CharField(label='Pelicula ID')
    
class UserForm(forms.Form):
    id = forms.CharField(label='User ID')