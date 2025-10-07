# biblioteca_projeto/urls.py
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from biblioteca import views

# A lista de nomes foi padronizada para "..._list" para corresponder aos templates
urlpatterns = [
    # --- Admin, Autenticação e Geral ---
    path('admin/', admin.site.urls),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.home_view, name='home'),

    # --- URLs para Funcionário ---
    path('funcionario/', views.consultar_funcionario, name='funcionario_list'), # NOME CORRIGIDO
    path('funcionario/cadastrar/', views.cadastrar_funcionario, name='cadastrar_funcionario'),
    path('funcionario/atualizar/<int:pk>/', views.atualizar_funcionario, name='atualizar_funcionario'),
    path('funcionario/excluir/<int:pk>/', views.excluir_funcionario, name='excluir_funcionario'),

    # --- URLs para Leitor ---
    path('leitor/', views.consultar_leitor, name='leitor_list'), # NOME CORRIGIDO
    path('leitor/cadastrar/', views.cadastrar_leitor, name='cadastrar_leitor'),
    path('leitor/atualizar/<int:pk>/', views.atualizar_leitor, name='atualizar_leitor'),
    path('leitor/excluir/<int:pk>/', views.excluir_leitor, name='excluir_leitor'),

    # --- URLs para Autor (NOVO) ---
    path('autor/', views.consultar_autor, name='autor_list'), # NOME CORRIGIDO
    path('autor/cadastrar/', views.cadastrar_autor, name='cadastrar_autor'),
    path('autor/atualizar/<int:pk>/', views.atualizar_autor, name='atualizar_autor'),
    path('autor/excluir/<int:pk>/', views.excluir_autor, name='excluir_autor'),

    # --- URLs para Livro (Obra) ---
    path('livro/', views.consultar_livro, name='livro_list'), # NOME CORRIGIDO
    path('livro/cadastrar/', views.cadastrar_livro, name='cadastrar_livro'),
    path('livro/atualizar/<int:pk>/', views.atualizar_livro, name='atualizar_livro'),
    path('livro/excluir/<int:pk>/', views.excluir_livro, name='excluir_livro'),

    # --- URLs para Exemplar (NOVO) ---
    path('exemplar/', views.consultar_exemplar, name='exemplar_list'), # NOME CORRIGIDO
    path('exemplar/cadastrar/', views.cadastrar_exemplar, name='cadastrar_exemplar'),
    path('exemplar/atualizar/<int:pk>/', views.atualizar_exemplar, name='atualizar_exemplar'),
    path('exemplar/excluir/<int:pk>/', views.excluir_exemplar, name='excluir_exemplar'),

    # --- URLs para Empréstimo ---
    path('emprestimo/', views.consultar_emprestimos, name='emprestimo_list'), # NOME CORRIGIDO
    path('emprestimo/cadastrar/', views.cadastrar_emprestimo, name='cadastrar_emprestimo'),
    path('emprestimo/atualizar/<int:pk>/', views.atualizar_emprestimo, name='atualizar_emprestimo'),
    path('emprestimo/excluir/<int:pk>/', views.excluir_emprestimo, name='excluir_emprestimo'),

    # --- URLs para Relatórios ---
    path('relatorio/', views.relatorio_index, name='relatorio_index'),
    path('relatorio/livros_emprestados/', views.relatorio_livros_emprestados, name='relatorio_livros_emprestados'),
    path('relatorio/historico_livro/', views.relatorio_historico_livro, name='relatorio_historico_livro'),
    path('relatorio/leitores_atrasados/', views.relatorio_leitores_atrasados, name='relatorio_leitores_atrasados'),

    # --- URL Pública para o Acervo ---
    path('acervo/', views.acervo_view, name='acervo'),
]

# Configuração para servir arquivos estáticos em modo de desenvolvimento
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)