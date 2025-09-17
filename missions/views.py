from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from missions.models import Mission
from .forms import MissionForm
from transactions.models import Transaction
from django.views.decorators.http import require_POST
from django.contrib import messages

@login_required
def create_mission_view(request):
    # Garante que o usuário logado é um pai
    if not hasattr(request.user, 'parent'):
        # Se não for, redireciona ou mostra um erro. Redirecionar para o dashboard é uma opção segura.
        return redirect('dashboard')

    if request.method == 'POST':
        form = MissionForm(request.POST, parent=request.user.parent)
        if form.is_valid():
            mission = form.save(commit=False)
            mission.parent = request.user.parent
            mission.save()
            return redirect('dashboard')
    else:
        form = MissionForm(parent=request.user.parent)
    
    return render(request, 'mission_create.html', {'form': form})

@require_POST
def complete_mission_view(request, pk):
    child_id = request.session.get('child_id')
    if not child_id:
        return redirect('child_login')

    mission = get_object_or_404(Mission, pk=pk)

    # Garante que a missão pertence ao filho logado e está pendente
    if mission.child.id == child_id and mission.status == 'pending':
        mission.status = 'completed'
        mission.save()
        messages.success(request, f'Missão "{mission.title}" marcada como concluída! Aguardando aprovação do seu responsável.')
    else:
        messages.error(request, "Ação não permitida.")

    return redirect('child_dashboard')

@require_POST
@login_required
def approve_mission_view(request, pk):
    mission = get_object_or_404(Mission, pk=pk)
    child = mission.child

    # Garante que o pai logado é o pai da criança da missão
    if mission.parent != request.user.parent or mission.status != 'completed':
        messages.error(request, "Ação não permitida.")
        return redirect('child_detail', pk=child.pk)

    # Lógica de negócio
    mission.status = 'approved'
    mission.save()

    child.total_points += mission.points_reward
    child.total_xp += mission.xp_reward
    child.missions_completed += 1
    child.save()

    # Cria a transação de ganho
    if mission.points_reward > 0:
        Transaction.objects.create(
            child=child,
            amount=mission.points_reward,
            description=f"Ganho da missão: {mission.title}",
            transaction_type='earn',
            is_approved=True
        )

    messages.success(request, f'Missão "{mission.title}" aprovada! Pontos e XP adicionados.')
    return redirect('child_detail', pk=child.pk)
