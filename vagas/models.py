from django.db import models


class Empresa(models.Model):
    razao_social = models.CharField(max_length=150)
    cnpj = models.CharField(max_length=14, unique=True)
    setor = models.CharField(max_length=80)
    site = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.razao_social

    class Meta:
        ordering = ["razao_social"]
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"


class Candidato(models.Model):
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=15)
    curriculo_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.nome

    class Meta:
        ordering = ["nome"]
        verbose_name = "Candidato"
        verbose_name_plural = "Candidatos"


class Vaga(models.Model):
    MODALIDADE_CHOICES = [
        ("Presencial", "presencial"),
        ("Remoto", "remoto"),
        ("Híbrido", "hibrido"),
    ]

    titulo = models.CharField(max_length=150)

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.PROTECT,
        related_name="vagas",
    )

    descricao = models.TextField()

    salario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    modalidade = models.CharField(
        max_length=20,
        choices=MODALIDADE_CHOICES,
    )

    aberta = models.BooleanField(default=True)

    publicada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo

    class Meta:
        ordering = ["-publicada_em"]
        verbose_name = "Vaga"
        verbose_name_plural = "Vagas"


class Candidatura(models.Model):
    class Status(models.TextChoices):
        ENVIADA = "enviada", "Enviada"
        EM_ANALISE = "em_analise", "Em análise"
        ENTREVISTA = "entrevista", "Entrevista"
        APROVADA = "aprovada", "Aprovada"
        RECUSADA = "recusada", "Recusada"

    vaga = models.ForeignKey(
        Vaga,
        on_delete=models.PROTECT,
        related_name="candidaturas",
    )
    candidato = models.ForeignKey(
        Candidato,
        on_delete=models.PROTECT,
        related_name="candidaturas",
    )
    data_candidatura = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ENVIADA,
    )
    pretensao_salarial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    carta_apresentacao = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.candidato} - {self.vaga}"

    class Meta:
        ordering = ["-data_candidatura"]
        verbose_name = "Candidatura"
        verbose_name_plural = "Candidaturas"
        constraints = [
            models.UniqueConstraint(
                fields=["vaga", "candidato"],
                name="unique_candidatura_vaga_candidato",
            )
        ]
