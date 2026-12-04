from decimal import Decimal, InvalidOperation

from django.db.models import Avg, Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Vaga
from .serializers import MODALIDADE_ALIASES, VagaSerializer


def _parse_bool_query_param(raw_value, param_name):
    normalized = raw_value.strip().lower()
    if normalized in {"true", "1", "sim"}:
        return True
    if normalized in {"false", "0", "nao", "não"}:
        return False
    raise ValidationError(
        {param_name: f"Valor inválido para '{param_name}'. Use 'true' ou 'false'."}
    )


class VagaViewSet(viewsets.ModelViewSet):
    """ViewSet CRUD completo para o recurso Vaga, com filtros e encerramento."""

    queryset = Vaga.objects.all()
    serializer_class = VagaSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        modalidade = params.get("modalidade")
        if modalidade is not None and modalidade.strip():
            normalized_modalidade = MODALIDADE_ALIASES.get(
                modalidade.strip().lower(), modalidade.strip()
            )
            queryset = queryset.filter(modalidade__iexact=normalized_modalidade)

        aberta = params.get("aberta")
        if aberta is not None and aberta.strip():
            queryset = queryset.filter(
                aberta=_parse_bool_query_param(aberta, "aberta")
            )

        salario_min = params.get("salario_min")
        if salario_min is not None and salario_min.strip():
            try:
                salario_min_decimal = Decimal(salario_min.strip())
            except (InvalidOperation, ValueError):
                raise ValidationError(
                    {
                        "salario_min": (
                            "Valor inválido para 'salario_min'. Informe um número válido."
                        )
                    }
                )
            queryset = queryset.filter(salario__gte=salario_min_decimal)

        return queryset

    @action(detail=True, methods=["post"], url_path="encerrar")
    def encerrar(self, request, pk=None):
        vaga = self.get_object()
        if not vaga.aberta:
            return Response(
                {"detail": "Esta vaga já está encerrada."},
                status=status.HTTP_409_CONFLICT,
            )

        vaga.aberta = False
        vaga.save(update_fields=["aberta"])
        serializer = self.get_serializer(vaga)
        return Response(serializer.data, status=status.HTTP_200_OK)


class VagaResumoAPIView(APIView):
    """Endpoint auxiliar baseado em APIView com estatísticas agregadas das vagas."""

    def get(self, request):
        agregados = Vaga.objects.aggregate(
            total_vagas=Count("id"),
            vagas_abertas=Count("id", filter=Q(aberta=True)),
            vagas_encerradas=Count("id", filter=Q(aberta=False)),
            salario_medio=Avg("salario"),
        )
        por_modalidade = {
            item["modalidade"]: item["total"]
            for item in Vaga.objects.values("modalidade").annotate(total=Count("id"))
        }
        salario_medio = agregados["salario_medio"]
        return Response(
            {
                "total_vagas": agregados["total_vagas"],
                "vagas_abertas": agregados["vagas_abertas"],
                "vagas_encerradas": agregados["vagas_encerradas"],
                "salario_medio": (
                    round(float(salario_medio), 2)
                    if salario_medio is not None
                    else None
                ),
                "por_modalidade": por_modalidade,
            },
            status=status.HTTP_200_OK,
        )
