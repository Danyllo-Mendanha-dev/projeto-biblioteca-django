# biblioteca/forms.py
from django import forms
from .models import Funcionario, Leitor, Livro, Autor, Exemplar, Emprestimo

# biblioteca/forms.py

# biblioteca/forms.py

class FuncionarioForm(forms.ModelForm):
    class Meta:
        model = Funcionario
        fields = ['nome', 'email', 'senha', 'telefone', 'cpf', 'endereco', 'data_nascimento']
        widgets = {
            'senha': forms.PasswordInput(),
            'data_nascimento': forms.DateInput(
                attrs={'type': 'date', 'placeholder': 'dd/mm/aaaa'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona a classe 'form-control' do Bootstrap a todos os campos
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            # Adiciona placeholders
            if field_name == 'nome':
                field.widget.attrs['placeholder'] = 'Digite o nome completo'
            if field_name == 'email':
                field.widget.attrs['placeholder'] = 'exemplo@email.com'
            # LINHA ADICIONADA ABAIXO
            if field_name == 'senha':
                field.widget.attrs['placeholder'] = 'Crie uma senha forte (ex: Letras e números)'
            if field_name == 'telefone':
                field.widget.attrs['placeholder'] = '(XX) XXXXX-XXXX'
            if field_name == 'cpf':
                field.widget.attrs['placeholder'] = '000.000.000-00'
            if field_name == 'endereco':
                field.widget.attrs['placeholder'] = 'Rua, Número, Bairro, Cidade - Estado'
                
# Em biblioteca/forms.py

class LeitorForm(forms.ModelForm):
    class Meta:
        model = Leitor
        fields = ['nome', 'cpf', 'email', 'telefone', 'endereco', 'data_nascimento']
        widgets = {
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona a classe 'form-control' e placeholders
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'nome':
                field.widget.attrs['placeholder'] = 'Digite o nome completo'
            if field_name == 'email':
                field.widget.attrs['placeholder'] = 'exemplo@email.com'
            if field_name == 'telefone':
                field.widget.attrs['placeholder'] = '(XX) XXXXX-XXXX'
            if field_name == 'cpf':
                field.widget.attrs['placeholder'] = '000.000.000-00'
            if field_name == 'endereco':
                field.widget.attrs['placeholder'] = 'Rua, Número, Bairro, Cidade - Estado'

# Em biblioteca/forms.py

class AutorForm(forms.ModelForm):
    class Meta:
        model = Autor
        fields = ['nome', 'nacionalidade', 'biografia']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona a classe 'form-control' e placeholders
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'nome':
                field.widget.attrs['placeholder'] = 'Digite o nome completo do autor'
            if field_name == 'nacionalidade':
                field.widget.attrs['placeholder'] = 'Ex: Brasileiro, Americano, etc.'
            if field_name == 'biografia':
                field.widget.attrs['rows'] = 4 # Define uma altura padrão para a biografia

# Em biblioteca/forms.py

class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ['nome', 'autores', 'isbn', 'genero', 'data_publicacao']
        widgets = {
            # Usar checkboxes para selecionar múltiplos autores é mais intuitivo
            'autores': forms.CheckboxSelectMultiple,
            'data_publicacao': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona a classe 'form-control' aos campos, exceto para os checkboxes
        for field_name, field in self.fields.items():
            if field.widget.input_type != 'checkbox':
                field.widget.attrs['class'] = 'form-control'
            if field_name == 'nome':
                field.widget.attrs['placeholder'] = 'Digite o título da obra'
            if field_name == 'isbn':
                field.widget.attrs['placeholder'] = '978-85-333-0222-0'
            if field_name == 'genero':
                field.widget.attrs['placeholder'] = 'Ficção, Romance, etc.'

class ExemplarForm(forms.ModelForm):
    class Meta:
        model = Exemplar
        fields = ['livro', 'numero_patrimonio', 'localizacao', 'data_aquisicao', 'status']
        widgets = {
            'data_aquisicao': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona a classe 'form-control' e placeholders
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'numero_patrimonio':
                field.widget.attrs['placeholder'] = 'Ex: 123456-ABC'
            if field_name == 'localizacao':
                field.widget.attrs['placeholder'] = 'Ex: Corredor A, Prateleira 3'

class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ['exemplar', 'leitor']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra para mostrar apenas exemplares disponíveis
        self.fields['exemplar'].queryset = Exemplar.objects.filter(status='disponivel').select_related('livro')
        # Adiciona a classe do Bootstrap
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'