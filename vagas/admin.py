from django.contrib import admin

from .models import Candidato, Candidatura, Empresa, Vaga


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "razao_social",
        "cnpj",
        "setor",
    )
    list_filter = ("setor",)
    search_fields = (
        "razao_social",
        "cnpj",
    )


@admin.register(Candidato)
class CandidatoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "email",
        "telefone",
    )
    list_filter = ("nome",)
    search_fields = (
        "nome",
        "email",
        "telefone",
    )


@admin.register(Vaga)
class VagaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "titulo",
        "empresa",
        "salario",
        "modalidade",
        "aberta",
        "publicada_em",
    )
    list_filter = (
        "modalidade",
        "aberta",
        "empresa",
        "publicada_em",
    )
    search_fields = (
        "titulo",
        "empresa__razao_social",
    )


@admin.register(Candidatura)
class CandidaturaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "candidato",
        "vaga",
        "status",
        "data_candidatura",
    )
    list_filter = (
        "status",
        "data_candidatura",
    )
    search_fields = (
        "candidato__nome",
        "candidato__email",
        "vaga__titulo",
    )
