from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CandidatoViewSet,
    CandidaturaViewSet,
    EmpresaViewSet,
    VagaResumoAPIView,
    VagaViewSet,
)

router = DefaultRouter()
router.register(r"vagas", VagaViewSet, basename="vaga")
router.register(r"empresas", EmpresaViewSet, basename="empresa")
router.register(r"candidatos", CandidatoViewSet, basename="candidato")
router.register(r"candidaturas", CandidaturaViewSet, basename="candidatura")

urlpatterns = [
    path("vagas/resumo/", VagaResumoAPIView.as_view(), name="vaga-resumo"),
    path("", include(router.urls)),
]
