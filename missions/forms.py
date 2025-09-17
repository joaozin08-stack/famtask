from django import forms
from .models import Mission

class MissionForm(forms.ModelForm):
    class Meta:
        model = Mission
        fields = ['child', 'title', 'description', 'points_reward', 'xp_reward']
        labels = {
            'child': 'Criança',
            'title': 'Título da Missão',
            'description': 'Descrição',
            'points_reward': 'Recompensa em Pontos',
            'xp_reward': 'Recompensa em XP',
        }

    def __init__(self, *args, **kwargs):
        parent = kwargs.pop('parent', None)
        super().__init__(*args, **kwargs)
        if parent:
            self.fields['child'].queryset = parent.children.all()
        
        # Adiciona classes do Bootstrap para estilização
        self.fields['child'].widget.attrs.update({'class': 'form-select'})
        self.fields['title'].widget.attrs.update({'class': 'form-control'})
        self.fields['description'].widget.attrs.update({'class': 'form-control'})
        self.fields['points_reward'].widget.attrs.update({'class': 'form-control'})
        self.fields['xp_reward'].widget.attrs.update({'class': 'form-control'})
