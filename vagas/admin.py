from django.contrib import admin
from .models import Vaga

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
        "publicada_em",
    )

    search_fields = (
        "titulo",
        "empresa",
    )

