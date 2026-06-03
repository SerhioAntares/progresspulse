from django import forms
from workouts.models import Plan, Group, Exercise
from django.forms import modelformset_factory
from django.forms import inlineformset_factory

class PlanForm(forms.ModelForm):
    class Meta:
        model = Plan
        fields = ['name', 'progress', 'description', 'is_public']

class GroupForm(forms.ModelForm):
    name = forms.CharField(
        label='Название',
        widget=forms.TextInput(attrs={'required': True}),
        error_messages={'required': 'Введите название комплекса'}
    )
    
    class Meta:
        model = Group
        fields = ['name', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    
class ExerciseForm(forms.ModelForm):
    name = forms.CharField(
        required=True,
        label='Название',
        max_length=50,
        widget=forms.TextInput(attrs={'required': True}),
        error_messages={'required': 'Введите название упражнения', 'max_length': 'Название не может быть длиннее 50 символов'}
    )

    base_value = forms.IntegerField(
        required=True,
        label='Базовое значение',
        widget=forms.NumberInput(attrs={'required': True}),
        error_messages={'required': 'Введите базовое значение', 'invalid': 'Введите число'}
    )

    progress = forms.IntegerField(
    required=True,
    label='Процент увеличения нагрузки',
    widget=forms.NumberInput(attrs={'required': True, 'step': '1'}),
    error_messages={'required': 'Введите процент увеличения'}
)

    class Meta:
        model = Exercise
        fields = ['name', 'unit', 'base_value', 'progress']

ExerciseFormSet = modelformset_factory(
    Exercise,
    form=ExerciseForm,
    extra=20,
    max_num=20,
    can_delete=False
)

GroupFormSet = inlineformset_factory(
    Plan, Group,
    form=GroupForm,
    extra=14,
    max_num=14,
    can_delete=False
)