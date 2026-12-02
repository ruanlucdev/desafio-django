from django.db import models

class Vaga(models.Model):
    MODALIDADE_CHOICES = [
        ("Presencial", "presencial"),
        ("Remoto", "remoto"),
        ("Híbrido", "hibrido"),
    ]

    titulo = models.CharField(max_length=150)

    empresa = models.CharField(max_length=120)

    descricao = models.TextField()

    salario = models.DecimalField(
        max_digits= 10,
        decimal_places=2
    ) 

    modalidade = models.CharField(
        max_length=20,
        choices = MODALIDADE_CHOICES
    )

    aberta = models.BooleanField(default=True)

    publicada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo

    class Meta:
        ordering = ["-publicada_em"]
        verbose_name = "Vaga"
        verbose_name_plural = "Vagas"