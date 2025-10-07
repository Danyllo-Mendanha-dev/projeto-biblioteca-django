# biblioteca/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import datetime
from django.core.exceptions import ValidationError

# --- Modelos Principais (Alinhados ao DER) ---

class Autor(models.Model):
    """
    Modelo para representar um autor de um livro.
    """
    nome = models.CharField(max_length=200)
    nacionalidade = models.CharField(max_length=100, blank=True, null=True)
    biografia = models.TextField(blank=True, null=True, help_text="Uma breve biografia do autor.")
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"
        ordering = ['nome']

class Livro(models.Model):
    """
    Modelo para representar a OBRA/TÍTULO, e não o exemplar físico.
    """
    nome = models.CharField(max_length=200, help_text="O nome ou título da obra.")
    autores = models.ManyToManyField(Autor, related_name='livros')
    isbn = models.CharField(max_length=17, unique=True, help_text="Padrão ISBN-13. Ex: 978-85-333-0222-0")
    genero = models.CharField(max_length=50, blank=True, null=True)
    data_publicacao = models.DateField(blank=True, null=True)
    # Campos de auditoria
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Livro (Obra)"
        verbose_name_plural = "Livros (Obras)"
        ordering = ['nome']

class Exemplar(models.Model):
    """
    Modelo para representar uma cópia física (exemplar) de um Livro.
    """
    STATUS_CHOICES = [
        ('disponivel', 'Disponível'),
        ('emprestado', 'Emprestado'),
        ('manutencao', 'Em Manutenção'),
        ('descartado', 'Descartado'),
    ]

    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name='exemplares')
    numero_patrimonio = models.CharField(max_length=50, unique=True, help_text="Código de patrimônio único do exemplar.")
    localizacao = models.CharField(max_length=100, blank=True, null=True, help_text="Ex: Corredor A, Prateleira 3")
    data_aquisicao = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='disponivel',
    )
    # Campos de auditoria
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.livro.nome} (Patrimônio: {self.numero_patrimonio})"

    class Meta:
        verbose_name = "Exemplar"
        verbose_name_plural = "Exemplares"
        ordering = ['livro__nome', 'numero_patrimonio']

class Emprestimo(models.Model):
    """
    Modelo para registrar o empréstimo de um EXEMPLAR para um leitor.
    """
    STATUS_CHOICES = [
        ('emprestado', 'Emprestado'), # Padronizado para minúsculo
        ('devolvido', 'Devolvido'),  # Padronizado para minúsculo
        ('atrasado', 'Atrasado'),    # Padronizado para minúsculo
    ]

    # --- Relacionamentos ---
    exemplar = models.ForeignKey(Exemplar, on_delete=models.PROTECT, related_name='emprestimos')
    leitor = models.ForeignKey('Leitor', on_delete=models.PROTECT, related_name='emprestimos')
    funcionario = models.ForeignKey('Funcionario', on_delete=models.SET_NULL, null=True, related_name='emprestimos_realizados')

    # --- Datas ---
    data_emprestimo = models.DateField(default=timezone.now)
    data_devolucao_prevista = models.DateField()
    data_devolucao_real = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='emprestado')

    # --- Auditoria ---
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Define a data de devolução prevista para 14 dias após o empréstimo, de forma mais robusta.
        if self._state.adding:
            self.data_devolucao_prevista = self.data_emprestimo + datetime.timedelta(days=14)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.exemplar} emprestado para {self.leitor.nome}"

    class Meta:
        verbose_name = "Empréstimo"
        verbose_name_plural = "Empréstimos"
        ordering = ['-data_emprestimo']

# --- Modelos de Pessoas ---

class Leitor(models.Model):
    nome = models.CharField(max_length=100)
    cpf = models.CharField(max_length=14, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    endereco = models.CharField(max_length=200, blank=True, null=True)
    data_nascimento = models.DateField(blank=True, null=True)
    # Campos de auditoria
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Leitor"
        verbose_name_plural = "Leitores"

class Funcionario(models.Model): # NOTA: O ideal é migrar para AbstractUser no futuro
    nome = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    # IMPORTANTE: A senha em texto puro é insegura.
    # Este campo deve ser substituído pelo sistema de autenticação do Django.
    senha = models.CharField(max_length=128)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    cpf = models.CharField(max_length=14, unique=True)
    endereco = models.CharField(max_length=200, blank=True, null=True)
    data_nascimento = models.DateField(blank=True, null=True)
    # Campos de auditoria
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Funcionário"
        verbose_name_plural = "Funcionários"