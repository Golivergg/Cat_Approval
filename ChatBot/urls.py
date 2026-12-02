from django.contrib import admin
from django.urls import path, include
from . import views
# from usuarios.views import inicio
# from usuarios.google import retorno_google

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name = "index"),
]