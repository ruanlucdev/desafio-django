from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Candidato, Candidatura, Empresa, Vaga
from .serializers import (
    CandidatoSerializer,
    CandidaturaSerializer,
    EmpresaSerializer,
    VagaSerializer,
)


class DadosBaseAPITests(APITestCase):
    """Dados compartilhados pelos testes dos endpoints da API."""

    def setUp(self):
        self.empresa = Empresa.objects.create(
            razao_social="Tech Brasil",
            cnpj="11111111000101",
            setor="Tecnologia",
        )
        self.outra_empresa = Empresa.objects.create(
            razao_social="Dados SA",
            cnpj="22222222000102",
            setor="Dados",
        )
        self.candidato = Candidato.objects.create(
            nome="Ana Souza",
            email="ana@example.com",
            telefone="98999990000",
        )
        self.outro_candidato = Candidato.objects.create(
            nome="Bruno Lima",
            email="bruno@example.com",
            telefone="98988880000",
        )
        self.vaga = Vaga.objects.create(
            titulo="Desenvolvedor Python",
            empresa=self.empresa,
            descricao="Atuar no backend com Django e DRF.",
            salario=Decimal("7500.00"),
            modalidade="Remoto",
            aberta=True,
        )

    def criar_candidatura(self, vaga=None, candidato=None):
        return Candidatura.objects.create(
            vaga=vaga or self.vaga,
            candidato=candidato or self.candidato,
            pretensao_salarial=Decimal("8000.00"),
            carta_apresentacao="Tenho experiência com desenvolvimento Python.",
        )


class VagaAPITests(DadosBaseAPITests):
    def test_serializer_tem_fields_explicitos_e_read_only(self):
        self.assertIsInstance(VagaSerializer.Meta.fields, (list, tuple))
        self.assertEqual(
            set(VagaSerializer.Meta.read_only_fields),
            {"id", "publicada_em"},
        )

    def test_crud_completo_vagas(self):
        list_url = reverse("vaga-list")
        resposta_lista = self.client.get(list_url)
        self.assertEqual(resposta_lista.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta_lista.data), 1)

        payload = {
            "id": 9999,
            "titulo": "Engenheiro de Software",
            "empresa": self.outra_empresa.pk,
            "descricao": "Desenvolvimento de APIs REST.",
            "salario": "9000.00",
            "modalidade": "hibrido",
            "aberta": True,
            "publicada_em": "2000-01-01T00:00:00Z",
        }
        resposta_criacao = self.client.post(list_url, payload, format="json")
        self.assertEqual(resposta_criacao.status_code, status.HTTP_201_CREATED)
        vaga_id = resposta_criacao.data["id"]
        self.assertNotEqual(vaga_id, 9999)
        self.assertEqual(resposta_criacao.data["modalidade"], "Híbrido")
        self.assertEqual(resposta_criacao.data["empresa"], self.outra_empresa.pk)
        self.assertNotEqual(resposta_criacao.data["publicada_em"][:4], "2000")

        detail_url = reverse("vaga-detail", kwargs={"pk": vaga_id})
        resposta_detalhe = self.client.get(detail_url)
        self.assertEqual(resposta_detalhe.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta_detalhe.data["titulo"], "Engenheiro de Software")

        payload_put = {
            "titulo": "Engenheiro Backend Senior",
            "empresa": self.empresa.pk,
            "descricao": "Arquitetura e desenvolvimento backend.",
            "salario": "12000.00",
            "modalidade": "remoto",
            "aberta": True,
        }
        resposta_put = self.client.put(detail_url, payload_put, format="json")
        self.assertEqual(resposta_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta_put.data["empresa"], self.empresa.pk)

        resposta_patch = self.client.patch(
            detail_url, {"salario": "13500.00"}, format="json"
        )
        self.assertEqual(resposta_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta_patch.data["salario"], "13500.00")

        resposta_delete = self.client.delete(detail_url)
        self.assertEqual(resposta_delete.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Vaga.objects.filter(pk=vaga_id).exists())

    def test_validacoes_de_titulo_salario_e_modalidade_retornam_400(self):
        payload = {
            "titulo": "Dev",
            "empresa": self.empresa.pk,
            "descricao": "Descrição válida",
            "salario": "0.00",
            "modalidade": "presencial",
        }
        resposta = self.client.post(reverse("vaga-list"), payload, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("titulo", resposta.data)
        self.assertIn("salario", resposta.data)

        payload["titulo"] = "Desenvolvedor válido"
        payload["salario"] = "1000.00"
        payload["modalidade"] = "modalidade-inexistente"
        resposta_modalidade = self.client.post(
            reverse("vaga-list"), payload, format="json"
        )
        self.assertEqual(resposta_modalidade.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("modalidade", resposta_modalidade.data)

    def test_empresa_inexistente_na_vaga_retorna_400(self):
        payload = {
            "titulo": "Desenvolvedor Python",
            "empresa": 999999,
            "descricao": "Descrição válida",
            "salario": "5000.00",
            "modalidade": "remoto",
        }
        resposta = self.client.post(reverse("vaga-list"), payload, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("empresa", resposta.data)
        self.assertIn("não encontrada", str(resposta.data["empresa"]))

    def test_filtro_por_empresa(self):
        Vaga.objects.create(
            titulo="Analista de Dados",
            empresa=self.outra_empresa,
            descricao="Análise de dados.",
            salario=Decimal("6000.00"),
            modalidade="Híbrido",
        )
        resposta = self.client.get(reverse("vaga-list"), {"empresa": self.empresa.pk})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 1)
        self.assertEqual(resposta.data[0]["empresa"], self.empresa.pk)

    def test_filtro_por_empresa_com_id_invalido_retorna_400(self):
        resposta = self.client.get(reverse("vaga-list"), {"empresa": "abc"})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("empresa", resposta.data)

    def test_filtros_antigos_continuam_funcionando(self):
        resposta_remoto = self.client.get(
            reverse("vaga-list"), {"modalidade": "remoto"}
        )
        self.assertEqual(resposta_remoto.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta_remoto.data), 1)

        resposta_abertas = self.client.get(reverse("vaga-list"), {"aberta": "true"})
        self.assertEqual(resposta_abertas.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta_abertas.data), 1)

        resposta_salario = self.client.get(
            reverse("vaga-list"), {"salario_min": "7000"}
        )
        self.assertEqual(resposta_salario.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta_salario.data), 1)

        self.assertEqual(
            self.client.get(reverse("vaga-list"), {"aberta": "talvez"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.get(reverse("vaga-list"), {"salario_min": "abc"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_id_inexistente_retorna_404(self):
        url = reverse("vaga-detail", kwargs={"pk": 999999})
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_metodos_nao_permitidos_retornam_405(self):
        list_url = reverse("vaga-list")
        self.assertEqual(
            self.client.put(list_url, {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.delete(list_url).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.get(
                reverse("vaga-encerrar", kwargs={"pk": self.vaga.pk})
            ).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertEqual(
            self.client.post(reverse("vaga-resumo"), {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_encerrar_vaga_e_conflito_409_quando_ja_encerrada(self):
        url = reverse("vaga-encerrar", kwargs={"pk": self.vaga.pk})
        resposta = self.client.post(url)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertFalse(resposta.data["aberta"])

        resposta_repetida = self.client.post(url)
        self.assertEqual(resposta_repetida.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", resposta_repetida.data)

    def test_excluir_vaga_com_candidatura_retorna_409(self):
        self.criar_candidatura()
        resposta = self.client.delete(
            reverse("vaga-detail", kwargs={"pk": self.vaga.pk})
        )
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", resposta.data)
        self.assertTrue(Vaga.objects.filter(pk=self.vaga.pk).exists())

    def test_resumo_retorna_estatisticas(self):
        resposta = self.client.get(reverse("vaga-resumo"))
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["total_vagas"], 1)
        self.assertEqual(resposta.data["vagas_abertas"], 1)
        self.assertEqual(resposta.data["vagas_encerradas"], 0)
        self.assertEqual(resposta.data["salario_medio"], 7500.0)


class EmpresaAPITests(DadosBaseAPITests):
    def test_serializer_empresa_tem_campos_explicitos(self):
        self.assertIsInstance(EmpresaSerializer.Meta.fields, (list, tuple))
        self.assertEqual(EmpresaSerializer.Meta.read_only_fields, ["id"])

    def test_criar_listar_detalhar_atualizar_e_excluir_empresa(self):
        list_url = reverse("empresa-list")
        payload = {
            "razao_social": "Nova Empresa",
            "cnpj": "33333333000103",
            "setor": "Tecnologia",
            "site": "https://exemplo.com",
        }
        criacao = self.client.post(list_url, payload, format="json")
        self.assertEqual(criacao.status_code, status.HTTP_201_CREATED)
        empresa_id = criacao.data["id"]

        listagem = self.client.get(list_url)
        self.assertEqual(listagem.status_code, status.HTTP_200_OK)
        self.assertTrue(any(item["id"] == empresa_id for item in listagem.data))

        detail_url = reverse("empresa-detail", kwargs={"pk": empresa_id})
        detalhe = self.client.get(detail_url)
        self.assertEqual(detalhe.status_code, status.HTTP_200_OK)

        atualizacao = self.client.patch(
            detail_url, {"setor": "Inovação"}, format="json"
        )
        self.assertEqual(atualizacao.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizacao.data["setor"], "Inovação")

        exclusao = self.client.delete(detail_url)
        self.assertEqual(exclusao.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Empresa.objects.filter(pk=empresa_id).exists())

    def test_cnpj_duplicado_retorna_400(self):
        payload = {
            "razao_social": "Empresa Repetida",
            "cnpj": self.empresa.cnpj,
            "setor": "Tecnologia",
        }
        resposta = self.client.post(reverse("empresa-list"), payload, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cnpj", resposta.data)

    def test_excluir_empresa_vinculada_a_vaga_retorna_409(self):
        resposta = self.client.delete(
            reverse("empresa-detail", kwargs={"pk": self.empresa.pk})
        )
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", resposta.data)
        self.assertTrue(Empresa.objects.filter(pk=self.empresa.pk).exists())

    def test_empresa_inexistente_retorna_404(self):
        url = reverse("empresa-detail", kwargs={"pk": 999999})
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido_em_empresas_retorna_405(self):
        self.assertEqual(
            self.client.put(reverse("empresa-list"), {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )


class CandidatoAPITests(DadosBaseAPITests):
    def test_serializer_candidato_tem_campos_explicitos(self):
        self.assertIsInstance(CandidatoSerializer.Meta.fields, (list, tuple))
        self.assertEqual(CandidatoSerializer.Meta.read_only_fields, ["id"])

    def test_criar_listar_detalhar_atualizar_e_excluir_candidato(self):
        list_url = reverse("candidato-list")
        payload = {
            "nome": "Carla Mendes",
            "email": "carla@example.com",
            "telefone": "98977770000",
            "curriculo_url": "https://exemplo.com/carla",
        }
        criacao = self.client.post(list_url, payload, format="json")
        self.assertEqual(criacao.status_code, status.HTTP_201_CREATED)
        candidato_id = criacao.data["id"]

        listagem = self.client.get(list_url)
        self.assertEqual(listagem.status_code, status.HTTP_200_OK)
        self.assertTrue(any(item["id"] == candidato_id for item in listagem.data))

        detail_url = reverse("candidato-detail", kwargs={"pk": candidato_id})
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

        atualizacao = self.client.patch(
            detail_url, {"telefone": "98966660000"}, format="json"
        )
        self.assertEqual(atualizacao.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizacao.data["telefone"], "98966660000")

        exclusao = self.client.delete(detail_url)
        self.assertEqual(exclusao.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Candidato.objects.filter(pk=candidato_id).exists())

    def test_email_duplicado_retorna_400(self):
        payload = {
            "nome": "Outra Ana",
            "email": self.candidato.email,
            "telefone": "98955550000",
        }
        resposta = self.client.post(reverse("candidato-list"), payload, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", resposta.data)

    def test_excluir_candidato_com_candidatura_retorna_409(self):
        self.criar_candidatura()
        resposta = self.client.delete(
            reverse("candidato-detail", kwargs={"pk": self.candidato.pk})
        )
        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", resposta.data)
        self.assertTrue(Candidato.objects.filter(pk=self.candidato.pk).exists())

    def test_candidato_inexistente_retorna_404(self):
        url = reverse("candidato-detail", kwargs={"pk": 999999})
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido_em_candidatos_retorna_405(self):
        self.assertEqual(
            self.client.put(reverse("candidato-list"), {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )


class CandidaturaAPITests(DadosBaseAPITests):
    def test_serializer_candidatura_tem_campos_explicitos(self):
        self.assertIsInstance(CandidaturaSerializer.Meta.fields, (list, tuple))
        self.assertEqual(
            set(CandidaturaSerializer.Meta.read_only_fields),
            {"id", "data_candidatura"},
        )

    def test_criar_listar_detalhar_atualizar_e_excluir_candidatura(self):
        list_url = reverse("candidatura-list")
        payload = {
            "vaga": self.vaga.pk,
            "candidato": self.candidato.pk,
            "status": "enviada",
            "pretensao_salarial": "8000.00",
            "carta_apresentacao": "Tenho interesse na oportunidade.",
        }
        criacao = self.client.post(list_url, payload, format="json")
        self.assertEqual(criacao.status_code, status.HTTP_201_CREATED)
        candidatura_id = criacao.data["id"]
        self.assertEqual(criacao.data["vaga"], self.vaga.pk)
        self.assertEqual(criacao.data["candidato"], self.candidato.pk)

        listagem = self.client.get(list_url)
        self.assertEqual(listagem.status_code, status.HTTP_200_OK)
        self.assertTrue(any(item["id"] == candidatura_id for item in listagem.data))

        detail_url = reverse("candidatura-detail", kwargs={"pk": candidatura_id})
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

        atualizacao = self.client.patch(
            detail_url, {"status": "em_analise"}, format="json"
        )
        self.assertEqual(atualizacao.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizacao.data["status"], "em_analise")

        exclusao = self.client.delete(detail_url)
        self.assertEqual(exclusao.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Candidatura.objects.filter(pk=candidatura_id).exists())

    def test_vaga_inexistente_na_candidatura_retorna_400(self):
        payload = {
            "vaga": 999999,
            "candidato": self.candidato.pk,
            "status": "enviada",
        }
        resposta = self.client.post(
            reverse("candidatura-list"), payload, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("vaga", resposta.data)

    def test_candidato_inexistente_na_candidatura_retorna_400(self):
        payload = {
            "vaga": self.vaga.pk,
            "candidato": 999999,
            "status": "enviada",
        }
        resposta = self.client.post(
            reverse("candidatura-list"), payload, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("candidato", resposta.data)

    def test_nao_permite_candidatura_duplicada_para_mesma_vaga_e_candidato(self):
        self.criar_candidatura()
        payload = {
            "vaga": self.vaga.pk,
            "candidato": self.candidato.pk,
            "status": "enviada",
        }
        resposta = self.client.post(
            reverse("candidatura-list"), payload, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_status_invalido_retorna_400(self):
        payload = {
            "vaga": self.vaga.pk,
            "candidato": self.outro_candidato.pk,
            "status": "status-inexistente",
        }
        resposta = self.client.post(
            reverse("candidatura-list"), payload, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("status", resposta.data)

    def test_candidatura_inexistente_retorna_404(self):
        url = reverse("candidatura-detail", kwargs={"pk": 999999})
        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_metodo_nao_permitido_em_candidaturas_retorna_405(self):
        self.assertEqual(
            self.client.put(reverse("candidatura-list"), {}, format="json").status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
