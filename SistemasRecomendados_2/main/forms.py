#encoding:utf-8
from django import forms
   
class UserForm(forms.Form):
    idUsuario = forms.CharField(label="Id de Usuario", widget=forms.TextInput, required=True)
    
class ArtistForm(forms.Form):
    idArtista = forms.CharField(label="Id del artista", widget=forms.TextInput, required=True)