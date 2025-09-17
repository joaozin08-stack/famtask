from django import forms
from .models import Reward

class RewardForm(forms.ModelForm):
    class Meta:
        model = Reward
        fields = ['child', 'name', 'description', 'cost']
        labels = {
            'child': 'Criança',
            'name': 'Nome da Recompensa',
            'description': 'Descrição',
            'cost': 'Custo em Pontos',
        }

    def __init__(self, *args, **kwargs):
        parent = kwargs.pop('parent', None)
        super().__init__(*args, **kwargs)
        if parent:
            self.fields['child'].queryset = parent.children.all()
        
        # Adiciona classes do Bootstrap para estilização
        self.fields['child'].widget.attrs.update({'class': 'form-select'})
        self.fields['name'].widget.attrs.update({'class': 'form-control'})
        self.fields['description'].widget.attrs.update({'class': 'form-control'})
        self.fields['cost'].widget.attrs.update({'class': 'form-control'})
