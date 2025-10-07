# biblioteca/views.py
from itertools import count
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.db.models import Q
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q, Sum, Case, When, IntegerField

# Importando todos os modelos e forms necessários de uma só vez
from .models import Funcionario, Leitor, Livro, Autor, Exemplar, Emprestimo
from .forms import (
    FuncionarioForm, LeitorForm, LivroForm, AutorForm, 
    ExemplarForm, EmprestimoForm
)

# --- Autenticação e Decorator ---

# NOTA: Esta autenticação é insegura. O próximo passo de segurança será substituí-la
# pelo sistema de autenticação do Django (django.contrib.auth).
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        senha = request.POST.get('senha')
        try:
            funcionario = Funcionario.objects.get(email=email)
            if funcionario.senha == senha:  # Comparação insegura de senha em texto
                request.session['funcionario_logado_id'] = funcionario.id
                request.session['funcionario_logado_nome'] = funcionario.nome
                messages.success(request, f"Bem-vindo, {funcionario.nome}!")
                return redirect('home')
            else:
                messages.error(request, "Email ou senha inválidos.")
        except Funcionario.DoesNotExist:
            messages.error(request, "Email ou senha inválidos.")
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush() # Limpa toda a sessão
    messages.info(request, "Você foi desconectado.")
    return redirect('login')

def funcionario_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if 'funcionario_logado_id' not in request.session:
            messages.warning(request, "Você precisa estar logado para acessar esta página.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

# --- Views Gerais ---

@funcionario_login_required
def home_view(request):
    # Contagens atualizadas para os novos modelos
    total_obras = Livro.objects.count()
    total_exemplares = Exemplar.objects.count()
    total_leitores = Leitor.objects.count()
    emprestimos_ativos = Emprestimo.objects.filter(status__in=['emprestado', 'atrasado']).count()

    context = {
        'total_obras': total_obras,
        'total_exemplares': total_exemplares,
        'total_leitores': total_leitores,
        'emprestimos_ativos': emprestimos_ativos,
    }
    return render(request, 'home.html', context)

# --- Views para Funcionário (CRUD) ---
# (Esta seção permanece a mesma, pois o modelo Funcionario não mudou estruturalmente)

@funcionario_login_required
def cadastrar_funcionario(request):
    if request.method == 'POST':
        form = FuncionarioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Funcionário cadastrado com sucesso!")
            return redirect('funcionario_list')
    else:
        form = FuncionarioForm()
    # ATUALIZADO para usar o novo template
    return render(request, 'funcionario/funcionario_form.html', {'form': form})

@funcionario_login_required
def consultar_funcionario(request):
    query = request.GET.get('q')
    funcionarios = Funcionario.objects.all().order_by('nome')
    if query:
        funcionarios = funcionarios.filter(Q(nome__icontains=query) | Q(email__icontains=query))
    return render(request, 'funcionario/consultar_funcionario.html', {'funcionarios': funcionarios})

@funcionario_login_required
def atualizar_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)
    if request.method == 'POST':
        # Passamos 'instance=funcionario' para que o formulário saiba que está editando
        form = FuncionarioForm(request.POST, instance=funcionario)
        if form.is_valid():
            form.save()
            messages.success(request, "Funcionário atualizado com sucesso!")
            return redirect('funcionario_list')
    else:
        form = FuncionarioForm(instance=funcionario)
    # ATUALIZADO para usar o novo template e passar o objeto
    return render(request, 'funcionario/funcionario_form.html', {'form': form, 'funcionario': funcionario})

# Adicione esta função em biblioteca/views.py

@funcionario_login_required
def excluir_funcionario(request, pk):
    funcionario = get_object_or_404(Funcionario, pk=pk)
    if request.method == 'POST':
        funcionario.delete()
        messages.success(request, "Funcionário excluído com sucesso!")
        return redirect('funcionario_list')
    # Para o método GET, você pode criar um template de confirmação
    return render(request, 'funcionario/excluir_funcionario.html', {'funcionario': funcionario})


# --- Views para Leitor (CRUD) ---
# (Esta seção também permanece a mesma)

# Em biblioteca/views.py

@funcionario_login_required
def cadastrar_leitor(request):
    if request.method == 'POST':
        form = LeitorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Leitor cadastrado com sucesso!")
            return redirect('leitor_list') # CORRIGIDO
    else:
        form = LeitorForm()
    return render(request, 'leitor/leitor_form.html', {'form': form})

# Adicione esta função em biblioteca/views.py

@funcionario_login_required
def consultar_leitor(request):
    query = request.GET.get('q')
    leitores = Leitor.objects.all().order_by('nome')

    if query:
        # Filtra por nome OU CPF que contenham o termo da busca
        leitores = leitores.filter(
            Q(nome__icontains=query) | Q(cpf__icontains=query)
        )
    
    # Renderiza o novo template padronizado que criamos
    return render(request, 'leitor/consultar_leitor.html', {'leitores': leitores, 'query': query})

@funcionario_login_required
def atualizar_leitor(request, pk):
    leitor = get_object_or_404(Leitor, pk=pk)
    if request.method == 'POST':
        form = LeitorForm(request.POST, instance=leitor)
        if form.is_valid():
            form.save()
            messages.success(request, "Leitor atualizado com sucesso!")
            return redirect('leitor_list') # CORRIGIDO
    else:
        form = LeitorForm(instance=leitor)
    return render(request, 'leitor/leitor_form.html', {'form': form, 'leitor': leitor})

@funcionario_login_required
def excluir_leitor(request, pk):
    leitor = get_object_or_404(Leitor, pk=pk)
    if request.method == 'POST':
        leitor.delete()
        messages.success(request, "Leitor excluído com sucesso!")
        return redirect('leitor_list') # CORRIGIDO
    return render(request, 'leitor/excluir_leitor.html', {'leitor': leitor})

# --- Views para Autor (CRUD - NOVO) ---

# Em biblioteca/views.py

@funcionario_login_required
def cadastrar_autor(request):
    if request.method == 'POST':
        form = AutorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Autor cadastrado com sucesso!")
            return redirect('autor_list')
    else:
        form = AutorForm()
    return render(request, 'autor/autor_form.html', {'form': form})

@funcionario_login_required
def consultar_autor(request):
    query = request.GET.get('q')
    autores = Autor.objects.all().order_by('nome')
    if query:
        autores = autores.filter(nome__icontains=query)
    return render(request, 'autor/consultar_autor.html', {'autores': autores})

@funcionario_login_required
def atualizar_autor(request, pk):
    autor = get_object_or_404(Autor, pk=pk)
    if request.method == 'POST':
        form = AutorForm(request.POST, instance=autor)
        if form.is_valid():
            form.save()
            messages.success(request, "Autor atualizado com sucesso!")
            return redirect('autor_list')
    else:
        form = AutorForm(instance=autor)
    return render(request, 'autor/autor_form.html', {'form': form, 'autor': autor})

@funcionario_login_required
def excluir_autor(request, pk):
    autor = get_object_or_404(Autor, pk=pk)
    if request.method == 'POST':
        autor.delete()
        messages.success(request, "Autor excluído com sucesso!")
        return redirect('autor_list')
    return render(request, 'autor/excluir_autor.html', {'autor': autor})

# --- Views para Livro (CRUD da OBRA/TÍTULO - ATUALIZADO) ---
# Em biblioteca/views.py

@funcionario_login_required
def cadastrar_livro(request):
    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Obra cadastrada com sucesso!")
            return redirect('livro_list') # CORRIGIDO
    else:
        form = LivroForm()
    # Usando o novo template unificado
    return render(request, 'livro/livro_form.html', {'form': form})

@funcionario_login_required
def consultar_livro(request):
    query = request.GET.get('q')
    livros = Livro.objects.prefetch_related('autores').all()
    if query:
        livros = livros.filter(
            Q(nome__icontains=query) | Q(isbn__icontains=query) | Q(autores__nome__icontains=query)
        ).distinct()
    return render(request, 'livro/consultar_livro.html', {'livros': livros})

@funcionario_login_required
def atualizar_livro(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Obra atualizada com sucesso!")
            return redirect('livro_list') # CORRIGIDO
    else:
        form = LivroForm(instance=livro)
    # Usando o novo template unificado
    return render(request, 'livro/livro_form.html', {'form': form, 'livro': livro})

@funcionario_login_required
def excluir_livro(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        livro.delete()
        messages.success(request, "Obra excluída com sucesso!")
        return redirect('livro_list') # CORRIGIDO
    # Usando o novo template de exclusão
    return render(request, 'livro/excluir_livro.html', {'livro': livro})

# --- Views para Exemplar (CRUD - NOVO) ---

# Em biblioteca/views.py

@funcionario_login_required
def cadastrar_exemplar(request):
    if request.method == 'POST':
        form = ExemplarForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Exemplar cadastrado com sucesso!")
            return redirect('exemplar_list')
    else:
        form = ExemplarForm()
    return render(request, 'exemplar/exemplar_form.html', {'form': form})

@funcionario_login_required
def consultar_exemplar(request):
    query = request.GET.get('q')
    exemplares = Exemplar.objects.select_related('livro').all()
    if query:
        exemplares = exemplares.filter(
            Q(numero_patrimonio__icontains=query) | Q(livro__nome__icontains=query)
        )
    return render(request, 'exemplar/consultar_exemplar.html', {'exemplares': exemplares})

@funcionario_login_required
def atualizar_exemplar(request, pk):
    exemplar = get_object_or_404(Exemplar, pk=pk)
    if request.method == 'POST':
        form = ExemplarForm(request.POST, instance=exemplar)
        if form.is_valid():
            form.save()
            messages.success(request, "Exemplar atualizado com sucesso!")
            return redirect('exemplar_list')
    else:
        form = ExemplarForm(instance=exemplar)
    return render(request, 'exemplar/exemplar_form.html', {'form': form, 'exemplar': exemplar})

@funcionario_login_required
def excluir_exemplar(request, pk):
    exemplar = get_object_or_404(Exemplar, pk=pk)
    if request.method == 'POST':
        # Adicionar lógica para impedir exclusão se o exemplar estiver emprestado
        if exemplar.status == 'emprestado':
            messages.error(request, "Não é possível excluir um exemplar que está atualmente emprestado.")
            return redirect('exemplar_list')
        exemplar.delete()
        messages.success(request, "Exemplar excluído com sucesso!")
        return redirect('exemplar_list')
    return render(request, 'exemplar/excluir_exemplar.html', {'exemplar': exemplar})

# --- Views para Empréstimo (CRUD - ATUALIZADO) ---

# Em biblioteca/views.py

@funcionario_login_required
@transaction.atomic
def cadastrar_emprestimo(request):
    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            exemplar = form.cleaned_data['exemplar']
            if exemplar.status != 'disponivel':
                messages.error(request, f"O exemplar '{exemplar}' não está disponível.")
                return render(request, 'emprestimo/emprestimo_form.html', {'form': form})
            
            emprestimo = form.save(commit=False)
            emprestimo.funcionario = get_object_or_404(Funcionario, pk=request.session.get('funcionario_logado_id'))
            emprestimo.save()
            
            exemplar.status = 'emprestado'
            exemplar.save()
            
            messages.success(request, f"Empréstimo de '{exemplar.livro.nome}' registrado!")
            return redirect('emprestimo_list') # CORRIGIDO
    else:
        form = EmprestimoForm()
    # Usando o novo template padronizado
    return render(request, 'emprestimo/emprestimo_form.html', {'form': form})

@funcionario_login_required
def consultar_emprestimos(request):
    hoje = timezone.now().date()
    Emprestimo.objects.filter(data_devolucao_prevista__lt=hoje, status='emprestado').update(status='atrasado')

    aba = request.GET.get('aba', 'andamento')
    query = Emprestimo.objects.select_related('exemplar__livro', 'leitor', 'funcionario')

    if aba == 'atrasados':
        emprestimos = query.filter(status='atrasado')
    elif aba == 'historico':
        emprestimos = query.filter(status='devolvido')
    else:
        emprestimos = query.filter(status='emprestado')
    
    context = {
        'emprestimos': emprestimos, 'aba_selecionada': aba,
        'count_andamento': query.filter(status='emprestado').count(),
        'count_atrasados': query.filter(status='atrasado').count(),
        'count_historico': query.filter(status='devolvido').count(),
    }
    return render(request, 'emprestimo/consultar_emprestimos.html', context)

@funcionario_login_required
@transaction.atomic
def atualizar_emprestimo(request, pk): # Devolução
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == 'POST':
        emprestimo.status = 'devolvido'
        emprestimo.data_devolucao_real = timezone.now().date()
        emprestimo.save()

        exemplar = emprestimo.exemplar
        exemplar.status = 'disponivel'
        exemplar.save()
        
        messages.success(request, f"Devolução de '{exemplar.livro.nome}' registrada.")
        return redirect('emprestimo_list') # CORRIGIDO
    # Usando o novo template padronizado
    return render(request, 'emprestimo/devolver_emprestimo.html', {'emprestimo': emprestimo})

@funcionario_login_required
@transaction.atomic
def excluir_emprestimo(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == 'POST':
        exemplar = emprestimo.exemplar
        if emprestimo.status in ['emprestado', 'atrasado']:
            exemplar.status = 'disponivel'
            exemplar.save()
        emprestimo.delete()
        messages.success(request, "Registro de empréstimo excluído com sucesso.")
        return redirect('emprestimo_list') # CORRIGIDO
    # Usando o novo template padronizado
    return render(request, 'emprestimo/excluir_emprestimo.html', {'emprestimo': emprestimo})

# --- Views de Relatórios (ATUALIZADO) ---

@funcionario_login_required
def relatorio_index(request):
    count_atrasados = Emprestimo.objects.filter(status='atrasado').count()
    return render(request, 'relatorio/relatorio.html', {'count_atrasados': count_atrasados})

@funcionario_login_required
def relatorio_livros_emprestados(request):
    emprestimos_ativos = Emprestimo.objects.filter(
        status__in=['emprestado', 'atrasado']
    ).select_related('exemplar__livro', 'leitor')
    return render(request, 'relatorio/livros_emprestados.html', {'emprestimos': emprestimos_ativos})

@funcionario_login_required
def relatorio_historico_livro(request):
    livro_id = request.GET.get('livro_id')
    todos_livros = Livro.objects.all().order_by('nome')
    livro_selecionado = None
    emprestimos = None

    if livro_id:
        livro_selecionado = get_object_or_404(Livro, pk=livro_id)
        # Busca empréstimos de todos os exemplares que pertencem a esta obra
        emprestimos = Emprestimo.objects.filter(
            exemplar__livro=livro_selecionado
        ).select_related('exemplar', 'leitor', 'funcionario').order_by('-data_emprestimo')

    context = {
        'todos_livros': todos_livros,
        'livro_selecionado': livro_selecionado,
        'emprestimos': emprestimos
    }
    return render(request, 'relatorio/historico_livro.html', context)

@funcionario_login_required
def relatorio_leitores_atrasados(request):
    hoje = timezone.now().date()
    Emprestimo.objects.filter(data_devolucao_prevista__lt=hoje, status='emprestado').update(status='atrasado')
    
    emprestimos_atrasados = Emprestimo.objects.filter(
        status='atrasado'
    ).select_related('exemplar__livro', 'leitor').order_by('leitor__nome', 'data_devolucao_prevista')
    
    return render(request, 'relatorio/leitores_atrasados.html', {'emprestimos_atrasados': emprestimos_atrasados})


# --- View Pública ---

def acervo_view(request):
    """
    Exibe o acervo público, com contagem de exemplares (versão corrigida).
    """
    query = request.GET.get('q')
    
    # Reescrevemos a contagem de 'exemplares_disponiveis' de uma forma mais explícita
    # para evitar o TypeError.
    livros_list = Livro.objects.annotate(
        total_exemplares=Count('exemplares'),
        exemplares_disponiveis=Sum(
            Case(
                When(exemplares__status='disponivel', then=1),
                default=0,
                output_field=IntegerField()
            )
        )
    ).prefetch_related('autores').order_by('nome')

    if query:
        livros_list = livros_list.filter(
            Q(nome__icontains=query) | Q(autores__nome__icontains=query)
        ).distinct()

    context = {
        'livros': livros_list,
        'query': query
    }
    
    return render(request, 'acervo.html', context)