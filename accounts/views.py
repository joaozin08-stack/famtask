from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from accounts.models import Child, Parent
from django.contrib.auth import authenticate, login as auth_login, logout

from rewards.models import Reward
from .forms import ChildLoginForm, ParentSignUpForm, ChildForm, ChildSetPasswordForm, CombinedLoginForm
from django.contrib.auth.hashers import make_password, check_password
from transactions.models import Transaction
from django.views.generic import View


def combined_login_view(request):
    if request.method == 'POST':
        form = CombinedLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Tenta autenticar como um usuário Django (Parent)
            user = authenticate(request, username=username, password=password)
            if user is not None and hasattr(user, 'parent'):
                auth_login(request, user)
                return redirect('dashboard')

            # Se não for um pai, tenta encontrar um filho
            try:
                child = Child.objects.get(username=username)
                # Se a senha do filho ainda não foi definida
                if not child.password:
                    request.session['child_id_to_set_password'] = child.id
                    request.session['child_username'] = child.username
                    return redirect('child_set_password')
                
                # Se a senha do filho já existe, verifica
                if check_password(password, child.password):
                    request.session['child_id'] = child.id
                    return redirect('child_dashboard')

            except Child.DoesNotExist:
                # O 'pass' aqui é intencional para que o fluxo continue e mostre o erro genérico
                pass
            
            # Se nenhuma das autenticações acima funcionar, exibe um erro genérico
            form.add_error(None, "Usuário ou senha incorretos.")
    else:
        form = CombinedLoginForm()
    
    return render(request, 'login.html', {'form': form})


class ParentSignUpView(View):
    form_class = ParentSignUpForm
    template_name = 'parent_signup.html'

    def get(self, request, *args, **kwargs):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True # Ativa o usuário
            user.save()

            Parent.objects.create(user=user)
            
            # Opcional: Logar o usuário diretamente após o cadastro
            # login(request, user)
            # return redirect('dashboard')

            return redirect('login') # Redireciona para o login

        return render(request, self.template_name, {'form': form})

@login_required
def child_create_view(request):
    if request.method == 'POST':
        form = ChildForm(request.POST, request.FILES)
        if form.is_valid():
            child = form.save(commit=False)
            child.parent = request.user.parent
            child.save()
            return redirect('dashboard')  # Redireciona para o dashboard
    else:
        form = ChildForm()
    return render(request, 'child_create.html', {'form': form})

# accounts/views.py
@login_required
def dashboard_view(request):
    if request.user.is_superuser:
        return redirect('admin:index')
    
    try:
        parent = request.user.parent
        children = parent.children.all()
        context = {
            'parent': parent,
            'children': children
        }
        return render(request, 'dashboard.html', context)
    except Parent.DoesNotExist:
        return redirect('login')


def child_login_view(request):
    if request.method == 'POST':
        form = ChildLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            try:
                child = Child.objects.get(username=username)
                
                # Se a senha ainda não foi definida (primeiro acesso)
                if not child.password:
                    request.session['child_id_to_set_password'] = child.id
                    request.session['child_username'] = child.username
                    return redirect('child_set_password')
                
                # Se a senha já existe, verifica
                if check_password(password, child.password):
                    request.session['child_id'] = child.id
                    # Redirecionar para o dashboard do filho
                    return redirect('child_dashboard')
                else:
                    form.add_error(None, "Usuário ou senha incorretos.")

            except Child.DoesNotExist:
                form.add_error(None, "Usuário ou senha incorretos.")
    else:
        form = ChildLoginForm()
    
    return render(request, 'child_login.html', {'form': form})

def child_set_password_view(request):
    child_id = request.session.get('child_id_to_set_password')
    if not child_id:
        return redirect('child_login')

    child = get_object_or_404(Child, id=child_id)

    if request.method == 'POST':
        form = ChildSetPasswordForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data['password']
            child.password = make_password(password)
            child.save()
            
            # Limpa a sessão temporária e loga a criança
            del request.session['child_id_to_set_password']
            if 'child_username' in request.session:
                del request.session['child_username']

            request.session['child_id'] = child.id
            # Redirecionar para o dashboard do filho
            return redirect('child_dashboard')
    else:
        form = ChildSetPasswordForm()

    return render(request, 'child_set_password.html', {'form': form})

def child_logout_view(request):
    if 'child_id' in request.session:
        del request.session['child_id']
    return redirect('login')


def parent_logout_view(request):
    logout(request)
    return redirect('login')


def child_dashboard_view(request):
    child_id = request.session.get('child_id')
    if not child_id:
        return redirect('child_login')

    child = get_object_or_404(Child, id=child_id)
    
    # Buscar missões pendentes e recompensas ativas
    pending_missions = child.missions.filter(status='pending')
    available_rewards = Reward.objects.filter(child=child, is_active=True)

    context = {
        'child': child,
        'missions': pending_missions,
        'rewards': available_rewards,
    }
    return render(request, 'child_dashboard.html', context)

# Adicione esta view para a página inicial

@login_required
def child_detail_view(request, pk):
    child = get_object_or_404(Child, pk=pk)
    # Garante que o pai logado só pode ver os detalhes do seu próprio filho
    if child.parent != request.user.parent:
        return redirect('dashboard') 

    context = {
        'child': child,
        'pending_missions': child.missions.filter(status='pending'),
        'completed_missions': child.missions.filter(status='completed'),
        'rewards': child.reward_set.filter(is_active=True),
    }
    return render(request, 'child_detail.html', context)

@login_required
def transaction_history_view(request, pk):
    child = get_object_or_404(Child, pk=pk)
    # Garante que o pai logado só pode ver o histórico do seu próprio filho
    if child.parent != request.user.parent:
        return redirect('dashboard')

    transactions = Transaction.objects.filter(child=child).order_by('-date')

    context = {
        'child': child,
        'transactions': transactions,
    }
    return render(request, 'transaction_history.html', context)

def child_transaction_history_view(request):
    child_id = request.session.get('child_id')
    if not child_id:
        return redirect('child_login')

    child = get_object_or_404(Child, id=child_id)
    transactions = Transaction.objects.filter(child=child).order_by('-date')

    context = {
        'child': child,
        'transactions': transactions,
    }
    return render(request, 'child_transaction_history.html', context)

class IndexView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        else:
            return redirect('login')