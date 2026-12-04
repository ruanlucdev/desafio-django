from rest_framework import serializers

from .models import Vaga

MODALIDADE_ALIASES = {
    "presencial": "Presencial",
    "remoto": "Remoto",
    "hibrido": "Híbrido",
    "híbrido": "Híbrido",
}


class VagaSerializer(serializers.ModelSerializer):
    """Serializer do recurso Vaga com validações e normalização de modalidade."""

    class Meta:
        model = Vaga
        fields = [
            "id",
            "titulo",
            "empresa",
            "descricao",
            "salario",
            "modalidade",
            "aberta",
            "publicada_em",
        ]
        read_only_fields = ["id", "publicada_em"]
        extra_kwargs = {
            "modalidade": {
                "error_messages": {
                    "invalid_choice": (
                        "Modalidade inválida. Escolha entre: Presencial, Remoto ou Híbrido."
                    ),
                }
            },
        }

    def to_internal_value(self, data):
        if hasattr(data, "copy"):
            mutable_data = data.copy()
        else:
            mutable_data = dict(data) if isinstance(data, dict) else data

        if isinstance(mutable_data, dict) and isinstance(
            mutable_data.get("modalidade"), str
        ):
            normalized = MODALIDADE_ALIASES.get(
                mutable_data["modalidade"].strip().lower()
            )
            if normalized:
                mutable_data["modalidade"] = normalized

        return super().to_internal_value(mutable_data)

    def validate_titulo(self, value):
        titulo_limpo = value.strip()
        if len(titulo_limpo) < 5:
            raise serializers.ValidationError(
                "O título da vaga deve ter pelo menos 5 caracteres."
            )
        return titulo_limpo

    def validate_salario(self, value):
        if value is None or value <= 0:
            raise serializers.ValidationError(
                "O salário deve ser maior que zero."
            )
        return value
