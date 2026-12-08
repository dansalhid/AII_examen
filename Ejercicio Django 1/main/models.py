#encoding:utf-8

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class vino(models.Model):
    idVino = models.TextField(primary_key=True)
    nombre = models.TextField(verbose_name='Nombre')
    precio = models.DecimalField(verbose_name='Precio')
    denominacionOrigen = models.TextField(verbose_name='Denominación Origen')
    tiposUvas = models.TextField(verbose_name='Tipos Uvas')
    
    def __str__(self):
            return self.nombre
        
    class Meta:
            ordering = ('nombre', )
    

class denominacionOrigen(models.model):
    idDenominacion = models.TextField(primary_key=True)
    nombre = models.TextField(verbose_name='Nombre')
    pais = models.TextField(verbose_name='Pais')
    
    def __str__(self):
            return self.nombre
        
    class Meta:
            ordering = ('nombre', )
    
class pais(models.Model):
    idPais = models.TextField(primary_key=True)
    nombre = models.TextField(verbose_name='Nombre')
    
    def __str__(self):
            return self.nombre
        
    class Meta:
            ordering = ('nombre', )

class tipo_uva(models.Model):
    idUva = models.TextField(primary_key=True)
    nombre = models.TextField(verbose_name='Nombre')
    
    def __str__(self):
            return self.nombre
        
    class Meta:
            ordering = ('nombre', )