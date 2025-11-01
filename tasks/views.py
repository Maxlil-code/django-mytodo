from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView as DjangoPasswordChangeView, PasswordChangeDoneView as DjangoPasswordChangeDoneView
from django.views import View
from django.urls import reverse_lazy
from .models import Task
from django.utils import timezone

class RegisterView(View):
    def get(self, request):
        form = UserCreationForm()
        return render(request, 'registration/register.html', {'form': form})
    
    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'Compte créé avec succès!')
            return redirect('task_list')
        return render(request, 'registration/register.html', {'form': form})

class UserLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True
    
    def form_valid(self, form):
        messages.success(self.request, 'Connexion réussie!')
        return super().form_valid(form)

class PasswordChangeView(DjangoPasswordChangeView):
    template_name = 'registration/password_change.html'
    success_url = reverse_lazy('password_change_done')
    
    def form_valid(self, form):
        messages.success(self.request, 'Mot de passe modifié avec succès!')
        return super().form_valid(form)

class PasswordChangeDoneView(DjangoPasswordChangeDoneView):
    template_name = 'registration/password_change_done.html'

@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)
    return render(request, 'tasks/task_list.html', {'tasks': tasks})

@login_required
def task_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        deadline = request.POST.get('deadline', '')
        
        if title:
            task = Task(title=title, description=description, user=request.user)
            if deadline:
                task.deadline = deadline
            task.save()
            messages.success(request, 'Tâche créée avec succès!')
            return redirect('task_list')
        else:
            messages.error(request, 'Le titre est obligatoire!')
    
    return render(request, 'tasks/task_form.html', {'action': 'Créer'})

@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        deadline = request.POST.get('deadline', '')
        
        if deadline:
            task.deadline = deadline
        else:
            task.deadline = None
            
        task.save()
        messages.success(request, 'Tâche modifiée avec succès!')
        return redirect('task_list')
    
    return render(request, 'tasks/task_form.html', {
        'task': task,
        'action': 'Modifier'
    })

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Tâche supprimée avec succès!')
        return redirect('task_list')
    
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

@login_required
def task_toggle_done(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_done = not task.is_done
    task.save()
    
    status = 'terminée' if task.is_done else 'non terminée'
    messages.success(request, f'Tâche marquée comme {status}!')
    return redirect('task_list')
