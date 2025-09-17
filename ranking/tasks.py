from celery import shared_task
from ranking.models import RankingWeight
from accounts.models import Child

@shared_task
def update_rankings_daily():
    for child in Child.objects.all():
        try:
            weights = RankingWeight.objects.get(parent=child.parent)
            ranking_score = (
                child.total_points * weights.points_weight +
                child.missions_completed * weights.missions_weight +
                child.badges_earned * weights.badges_weight
            )
            # Aqui você salvaria o score no modelo apropriado
            print(f"Score atualizado para {child.name}: {ranking_score}")
        except RankingWeight.DoesNotExist:
            continue