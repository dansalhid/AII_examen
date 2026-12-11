from django.shortcuts import render
from main.recommendations import *
from main.models import *
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required

def index(request): 
    return render(request,'index.html')

def populateDB(request):
    populate_database() 
    return render(request, 'populate.html')

def loadRS(request):
    load_similarities()
    return render(request,'loadRS.html')