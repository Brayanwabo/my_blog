"""
URL configuration for myblog_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from blog import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='home'),
    path('admin/', admin.site.urls),
    path('post/<slug:slug>/', views.post_list, name='post_list'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('ajouter-article/', views.creer_article, name='ajouter_article'),   
    path('profil/', views.profil, name='profil'),
    path('profil/edit/', views.edit_profile, name='edit_profile'),
    path('article/<slug:slug>/edit/', views.edit_article, name='edit_article'),
    path('article/<slug:slug>/delete/', views.delete_article, name='delete_article'),
    path('search/', views.search_articles, name='search'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
