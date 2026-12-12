from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Empresa, Vaga
from .serializers import VagaSerializer


class VagaAPITests(APITestCase):
    def setUp(self):
        self.empresa_tech = Empresa.objects.create(
            razao_social="Tech Brasil",
            cnpj="11111111000101",
            setor="Tecnologia",
        )
        self.empresa_dados = Empresa.objects.create(
            razao_social="Dados SA",
            cnpj="22222222000102",
            setor="Dados",
        )
        self.empresa_qualidade = Empresa.objects.create(
            razao_social="Qualidade Ltda",
            cnpj="33333333000103",
            setor="Qualidade",
        )
        self.empresa_inovacao = Empresa.objects.create(
            razao_social="Inovação",
            cnpj="44444444000104",
            setor="Tecnologia",
        )
        self.empresa_x = Empresa.objects.create(
            razao_social="Empresa X",
            cnpj="55555555000105",
            setor="Geral",
        )
        self.vaga_remota = Vaga.objects.create(
            titulo="Desenvolvedor Python",
            empresa=self.empresa_tech,
            descricao="Atuar no backend com Django e DRF.",
            salario=Decimal("7500.00"),
            modalidade="Remoto",
            aberta=True,
        )
        self.vaga_hibrida = Vaga.objects.create(
            titulo="Analista de Dados",
            empresa=self.empresa_dados,
            descricao="Modelagem e pipelines de dados.",
            salario=Decimal("5200.00"),
            modalidade="Híbrido",
            aberta=True,
        )
        self.vaga_encerrada = Vaga.objects.create(
            titulo="Estágio em QA",
            empresa=self.empresa_qualidade,
            descricao="Testes manuais e automatizados.",
            salario=Decimal("2000.00"),
            modalidade="Presencial",
            aberta=False,
        )

    def test_serializer_tem_fields_explicitos_e_read_only(self):
        self.assertIsInstance(VagaSerializer.Meta.fields, (list, tuple))
        self.assertEqual(
            set(VagaSerializer.Meta.read_only_fields),
            {"id", "publicada_em"},
        )

    def test_crud_completo_vagas(self):
        # GET list -> 200
        list_url = reverse("vaga-list")
        resp_list = self.client.get(list_url)
        self.assertEqual(resp_list.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_list.data), 3)

        # POST create -> 201 (com modalidade minúscula e campos read-only ignorados)
        payload = {
            "id": 9999,
            "titulo": "Engenheiro de Software",
            "empresa": self.empresa_inovacao.pk,
            "descricao": "Desenvolvimento de APIs REST.",
            "salario": "9000.00",
            "modalidade": "hibrido",
            "aberta": True,
            "publicada_em": "2000-01-01T00:00:00Z",
        }
        resp_create = self.client.post(list_url, payload, format="json")
        self.assertEqual(resp_create.status_code, status.HTTP_201_CREATED)
        created_id = resp_create.data["id"]
        self.assertNotEqual(created_id, 9999)
        self.assertEqual(resp_create.data["modalidade"], "Híbrido")
        self.assertNotEqual(
            resp_create.data["publicada_em"][:4], "2000"
        )

        detail_url = reverse("vaga-detail", kwargs={"pk": created_id})

        # GET detail -> 200
        resp_detail = self.client.get(detail_url)
        self.assertEqual(resp_detail.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_detail.data["titulo"], "Engenheiro de Software")

        # PUT update -> 200
        put_payload = {
            "titulo": "Engenheiro Backend Sênior",
            "empresa": self.empresa_inovacao.pk,
            "descricao": "Arquitetura e liderança técnica.",
            "salario": "12000.00",
            "modalidade": "remoto",
            "aberta": True,
        }
        resp_put = self.client.put(detail_url, put_payload, format="json")
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_put.data["titulo"], "Engenheiro Backend Sênior")
        self.assertEqual(resp_put.data["modalidade"], "Remoto")

        # PATCH partial update -> 200
        resp_patch = self.client.patch(
            detail_url, {"salario": "13500.00"}, format="json"
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_patch.data["salario"], "13500.00")

        # DELETE -> 204
        resp_delete = self.client.delete(detail_url)
        self.assertEqual(resp_delete.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Vaga.objects.filter(pk=created_id).exists())

    def test_validacoes_serializer_retornam_400_em_portugues(self):
        list_url = reverse("vaga-list")
        payload_invalido = {
            "titulo": "Dev",
            "empresa": self.empresa_x.pk,
            "descricao": "Descrição válida",
            "salario": "0.00",
            "modalidade": "remoto",
        }
        resp = self.client.post(list_url, payload_invalido, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("titulo", resp.data)
        self.assertIn("salario", resp.data)
        self.assertIn("5 caracteres", str(resp.data["titulo"][0]))
        self.assertIn("maior que zero", str(resp.data["salario"][0]))

        # Título com espaços apenas não deve burlar o tamanho mínimo
        payload_espacos = {
            "titulo": "   abc  ",
            "empresa": self.empresa_x.pk,
            "descricao": "Descrição válida",
            "salario": "-100.00",
            "modalidade": "presencial",
        }
        resp_espacos = self.client.post(list_url, payload_espacos, format="json")
        self.assertEqual(resp_espacos.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("titulo", resp_espacos.data)
        self.assertIn("salario", resp_espacos.data)

    def test_erros_404_e_405(self):
        # 404 para ID inexistente
        inexistente_url = reverse("vaga-detail", kwargs={"pk": 999999})
        self.assertEqual(self.client.get(inexistente_url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(inexistente_url).status_code, status.HTTP_404_NOT_FOUND)

        # 405 para métodos não permitidos
        list_url = reverse("vaga-list")
        self.assertEqual(self.client.put(list_url, {}, format="json").status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(self.client.delete(list_url).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        encerrar_url = reverse("vaga-encerrar", kwargs={"pk": self.vaga_remota.pk})
        self.assertEqual(self.client.get(encerrar_url).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        resumo_url = reverse("vaga-resumo")
        self.assertEqual(self.client.post(resumo_url, {}, format="json").status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_filtros_listagem(self):
        list_url = reverse("vaga-list")

        # Filtro por modalidade (minúscula e acentuada/sem acento)
        resp_remoto = self.client.get(list_url, {"modalidade": "remoto"})
        self.assertEqual(resp_remoto.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_remoto.data), 1)
        self.assertEqual(resp_remoto.data[0]["id"], self.vaga_remota.pk)

        resp_hibrido = self.client.get(list_url, {"modalidade": "hibrido"})
        self.assertEqual(resp_hibrido.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_hibrido.data), 1)
        self.assertEqual(resp_hibrido.data[0]["id"], self.vaga_hibrida.pk)

        # Filtro por aberta
        resp_abertas = self.client.get(list_url, {"aberta": "true"})
        self.assertEqual(resp_abertas.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_abertas.data), 2)

        resp_fechadas = self.client.get(list_url, {"aberta": "false"})
        self.assertEqual(resp_fechadas.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_fechadas.data), 1)
        self.assertEqual(resp_fechadas.data[0]["id"], self.vaga_encerrada.pk)

        # Filtro por salario_min
        resp_salario = self.client.get(list_url, {"salario_min": "6000"})
        self.assertEqual(resp_salario.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_salario.data), 1)
        self.assertEqual(resp_salario.data[0]["id"], self.vaga_remota.pk)

        # Parâmetros inválidos retornam 400
        self.assertEqual(
            self.client.get(list_url, {"aberta": "talvez"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.get(list_url, {"salario_min": "abc"}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_action_encerrar_e_conflito_409(self):
        encerrar_url = reverse("vaga-encerrar", kwargs={"pk": self.vaga_remota.pk})

        # Primeira chamada encerra a vaga -> 200
        resp_ok = self.client.post(encerrar_url)
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertFalse(resp_ok.data["aberta"])
        self.vaga_remota.refresh_from_db()
        self.assertFalse(self.vaga_remota.aberta)

        # Segunda chamada em vaga já encerrada -> 409
        resp_conflict = self.client.post(encerrar_url)
        self.assertEqual(resp_conflict.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", resp_conflict.data)

    def test_rota_auxiliar_resumo_apiview(self):
        resumo_url = reverse("vaga-resumo")
        resp = self.client.get(resumo_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["total_vagas"], 3)
        self.assertEqual(resp.data["vagas_abertas"], 2)
        self.assertEqual(resp.data["vagas_encerradas"], 1)
        self.assertEqual(resp.data["salario_medio"], 4900.0)
        self.assertEqual(
            resp.data["por_modalidade"],
            {"Remoto": 1, "Híbrido": 1, "Presencial": 1},
        )
