from urllib import request
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from django.db.models import Q
from .models import Article
from .forms import RegisterForm, LoginForm, CommentForm
from django.utils import timezone
from .forms import ArticleForm


# Create your views here.
def home(request):
    all_articles = Article.objects.all().order_by('-published_date')
    
    # Séparer les articles du jour et les articles récents
    today = timezone.now().date()
    today_articles = all_articles.filter(published_date__date=today)
    recent_articles = all_articles.exclude(published_date__date=today)
    
    # Article vedette (le plus récent)
    featured_article = all_articles.first()
    
    # Articles pour la sidebar (tous sauf le premier, limité à 10)
    sidebar_articles = all_articles[1:11]
    
    context = {
        'today_articles': today_articles,
        'recent_articles': recent_articles,
        'featured_article': featured_article,
        'sidebar_articles': sidebar_articles,
    }
    return render(request, 'index.html', context)

def post_list(request, slug):
    post = get_object_or_404(Article, slug=slug)
    
    # Traiter l'ajout de commentaire
    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Votre commentaire a été publié!')
            return redirect('post_list', slug=slug)
    else:
        form = CommentForm()
    
    context = {
        'post': post,
        'form': form,
    }
    return render(request, 'postlist.html', context)


def register(request):
    """Vue pour l'inscription des nouveaux utilisateurs"""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Inscription réussie ! Bienvenue!')
            return redirect('home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = RegisterForm()
    
    return render(request, 'register.html', {'form': form})


def login_view(request):
    """Vue pour la connexion des utilisateurs"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {username}!')
                return redirect('home')
            else:
                messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """Vue pour la déconnexion"""
    logout(request)
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('home')



@login_required
def creer_article(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)  # request.FILES pour l'image
        if form.is_valid():
            article = form.save(commit=False)   # ne pas encore sauvegarder
            article.author = request.user        # assigne l'auteur connecté
            article.slug = slugify(article.title) 
            article.published_date = timezone.now()  # date actuelle
            article.save()
            return redirect('home')  # redirige vers la page d'accueil ou une page de succès
    else:
        form = ArticleForm()

    return render(request, 'Ajout_aticle.html', {'form': form})

@login_required
def profil(request):
    articles = Article.objects.filter(author=request.user).order_by('-published_date')
    context = {
        'articles': articles,
        'stats': {
            'total_articles': articles.count(),
            'total_comments': request.user.comments.count(),
        }
    }
    return render(request, 'profil.html', context)

@login_required
def edit_profile(request):
    """Vue pour modifier le profil de l'utilisateur"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès!')
            return redirect('profil')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'edit_profile.html', {'form': form})

@login_required
def edit_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    
    # Vérifier que l'utilisateur est l'auteur
    if article.author != request.user:
        messages.error(request, 'Vous n\'avez pas la permission de modifier cet article.')
        return redirect('profil')
    
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            article.slug = slugify(article.title)
            article.save()
            messages.success(request, 'Article modifié avec succès!')
            return redirect('profil')
    else:
        form = ArticleForm(instance=article)
    
    return render(request, 'Ajout_aticle.html', {'form': form, 'is_edit': True})

@login_required
def delete_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    
    # Vérifier que l'utilisateur est l'auteur
    if article.author != request.user:
        messages.error(request, 'Vous n\'avez pas la permission de supprimer cet article.')
        return redirect('profil')
    
    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Article supprimé avec succès!')
        return redirect('profil')
    
    return render(request, 'delete_article.html', {'article': article})

def search_articles(request):
    """Vue pour rechercher des articles"""
    query = request.GET.get('q', '')
    results = []
    
    if query:
        # Recherche dans le titre et le contenu
        results = Article.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).order_by('-published_date')
    
    context = {
        'query': query,
        'results': results,
        'count': results.count() if query else 0,
    }
    return render(request, 'search_results.html', context)   