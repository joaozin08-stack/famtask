from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Reward
from .forms import RewardForm
from accounts.models import Child
from transactions.models import Transaction

@login_required
def create_reward_view(request):
    # Garante que o usuário logado é um pai
    if not hasattr(request.user, 'parent'):
        return redirect('dashboard')

    if request.method == 'POST':
        form = RewardForm(request.POST, parent=request.user.parent)
        if form.is_valid():
            reward = form.save(commit=False)
            reward.parent = request.user.parent
            reward.save()
            return redirect('dashboard')
    else:
        form = RewardForm(parent=request.user.parent)
    
    return render(request, 'reward_create.html', {'form': form})

@require_POST
@login_required
def redeem_reward_view(request, pk):
    reward = get_object_or_404(Reward, pk=pk)
    child = reward.child

    # Validações de segurança e de negócio
    if reward.parent != request.user.parent or not reward.is_active:
        messages.error(request, "Ação não permitida.")
        return redirect('child_detail', pk=child.pk)

    if child.total_points < reward.cost:
        messages.error(request, "Pontos insuficientes para resgatar esta recompensa.")
        return redirect('child_detail', pk=child.pk)

    # Lógica de negócio
    child.total_points -= reward.cost
    child.save()

    reward.is_active = False
    reward.save()

    Transaction.objects.create(
        child=child,
        amount=-reward.cost,
        description=f"Resgate da recompensa: {reward.name}",
        transaction_type='spend',
        is_approved=True
    )

    messages.success(request, f'Recompensa "{reward.name}" resgatada com sucesso!')
    return redirect('child_detail', pk=child.pk)

@require_POST
def child_redeem_reward_view(request, pk):
    child_id = request.session.get('child_id')
    if not child_id:
        messages.error(request, "Você precisa estar logado como criança para resgatar recompensas.")
        return redirect('child_login')

    child = get_object_or_404(Child, id=child_id)
    reward = get_object_or_404(Reward, pk=pk)

    # Validações de segurança e de negócio
    if reward.child != child or not reward.is_active:
        messages.error(request, "Recompensa inválida ou não disponível.")
        return redirect('child_dashboard')

    if child.total_points < reward.cost:
        messages.error(request, "Você não tem pontos suficientes para resgatar esta recompensa.")
        return redirect('child_dashboard')

    # Lógica de negócio
    child.total_points -= reward.cost
    child.save()

    reward.is_active = False
    reward.save()

    Transaction.objects.create(
        child=child,
        amount=-reward.cost,
        description=f"Resgate da recompensa: {reward.name}",
        transaction_type='spend',
        is_approved=True
    )

    messages.success(request, f'Recompensa "{reward.name}" resgatada com sucesso!')
    return redirect('child_dashboard')
