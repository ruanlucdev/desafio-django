from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Candidato, Candidatura, Empresa, Vaga

MODALIDADE_ALIASES = {
    "presencial": "Presencial",
    "remoto": "Remoto",
    "hibrido": "Híbrido",
    "híbrido": "Híbrido",
}


class EmpresaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Empresa
        fields = [
            "id",
            "razao_social",
            "cnpj",
            "setor",
            "site",
        ]
        read_only_fields = ["id"]


class CandidatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidato
        fields = [
            "id",
            "nome",
            "email",
            "telefone",
            "curriculo_url",
        ]
        read_only_fields = ["id"]


class VagaSerializer(serializers.ModelSerializer):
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
            "empresa": {
                "error_messages": {
                    "does_not_exist": "Empresa com ID {pk_value} não encontrada.",
                    "incorrect_type": "ID de empresa inválido.",
                }
            },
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


class CandidaturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidatura
        fields = [
            "id",
            "vaga",
            "candidato",
            "data_candidatura",
            "status",
            "pretensao_salarial",
            "carta_apresentacao",
        ]
        read_only_fields = ["id", "data_candidatura"]
        validators = [
            UniqueTogetherValidator(
                queryset=Candidatura.objects.all(),
                fields=["vaga", "candidato"],
                message="Este candidato já possui candidatura registrada para esta vaga.",
            )
        ]
        extra_kwargs = {
            "vaga": {
                "error_messages": {
                    "does_not_exist": "Vaga com ID {pk_value} não encontrada.",
                    "incorrect_type": "ID de vaga inválido.",
                }
            },
            "candidato": {
                "error_messages": {
                    "does_not_exist": "Candidato com ID {pk_value} não encontrado.",
                    "incorrect_type": "ID de candidato inválido.",
                }
            },
            "status": {
                "error_messages": {
                    "invalid_choice": (
                        "Status inválido. Escolha entre: enviada, em_analise, entrevista, aprovada ou recusada."
                    ),
                }
            },
        }

    def validate_pretensao_salarial(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                "A pretensão salarial deve ser maior que zero."
            )
        return value
