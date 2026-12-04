from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import VagaResumoAPIView, VagaViewSet

router = DefaultRouter()
router.register(r"vagas", VagaViewSet, basename="vaga")

urlpatterns = [
    path("vagas/resumo/", VagaResumoAPIView.as_view(), name="vaga-resumo"),
    path("", include(router.urls)),
]
