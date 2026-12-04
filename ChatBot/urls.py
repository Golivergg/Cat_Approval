from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.i18n import set_language

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.entrar, name='login'),
    path('registro/', views.registrar, name='registro'),
    path('chats/<int:chat_id>/', views.index, name='chat'),
    path('configuracoes/', views.configuracoes, name='configuracoes'),
    path('idioma/', set_language, name='set_language'),
    path('chats/<int:chat_id>/configuracoes/', views.configuracoes, name='configuracoes_chat'),
    path('suporte/', views.suporte, name='suporte'),
    path('suporte/<int:conversa_id>/', views.suporte, name='conversa_suporte'),
    path('visitante/', views.atualizar_visitante, name='atualizar_visitante'),
    path('avatar/', views.avatar, name='avatar'),
    path('logout/', LogoutView.as_view(next_page='index'), name='logout'),
]
