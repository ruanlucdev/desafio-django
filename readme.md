# Vagas de Emprego - Desafio de Django

API REST feita com Django e Django REST Framework para o Desafio de Django.

**Grupo 41**
- Nome Ruan Lucas Almeida Lima
- Nome Mileena Costa Marques
- Nome Camilla Victória Ferreira Costa
- Nome Lucas Lima Diniz
- Nome Heriton Jones de Carvalho Sousa

## Problema

Um portal de empregos precisa gerenciar empresas contratantes, vagas publicadas, candidatos e candidaturas. Esta API REST permite o cadastro e gerenciamento completo de **Empresas**, **Vagas**, **Candidatos** e **Candidaturas**, oferecendo filtros na listagem de vagas, encerramento de vagas, proteção contra exclusão de registros vinculados e um endpoint de resumo com estatísticas.

## Tecnologias

- **Python 3.12+**
- **Django 5.2.20**
- **Django REST Framework**
- **MySQL 8.0** (`mysqlclient`)
- **python-dotenv**
- **Docker e Docker Compose**

## Estrutura do Projeto

```text
lima-projeto-1/
├── core/                         # Configurações do projeto, rotas raiz, ASGI e WSGI
├── docker/
│   └── init/
│       └── 01-grant-test-db.sh   # Concede permissões para o banco de testes (test_<DB_NAME>)
├── docs/
│   └── diagrama-er.mmd           # Diagrama Entidade-Relacionamento (Mermaid)
├── vagas/                        # App principal (models, serializers, views, urls, admin, tests)
├── .dockerignore
├── .env.example                  # Modelo de variáveis de ambiente
├── .gitignore
├── docker-compose.yml            # Serviços db (MySQL 8.0) e web (Django)
├── Dockerfile
├── manage.py
├── readme.md
└── requirements.txt
```

## Como instalar e rodar

Requisitos: Python 3.12 ou superior.

```bash
git clone https://github.com/ruanlucdev/desafio-django.git
cd desafio-django
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- API: http://127.0.0.1:8000/api/vagas/
- Admin: http://127.0.0.1:8000/admin/

Para rodar os testes automatizados:

```bash
python manage.py test
```
## Endpoints

| Verbo  | Rota                        | Descrição                              | Status |
|--------|-----------------------------|----------------------------------------|--------|
| GET    | /api/vagas/               | Lista as vagas                         | 200 |
| POST   | /api/vagas/               | Cria uma vaga                          | 201 |
| GET    | /api/vagas/<id>/          | Detalha uma vaga                       | 200 |
| PUT    | /api/vagas/<id>/          | Substitui uma vaga                     | 200 |
| PATCH  | /api/vagas/<id>/          | Altera uma vaga parcialmente           | 200 |
| DELETE | /api/vagas/<id>/          | Remove uma vaga                        | 204 |
| POST   | /api/vagas/<id>/encerrar/ | Encerra a vaga (aberta=false)        | 200 |
| GET    | /api/vagas/resumo/        | Resumo com totais e salário médio      | 200 |

A rota principal usa ModelViewSet com DefaultRouter. A rota /api/vagas/resumo/ é a auxiliar, feita com APIView.

## Filtros

Na listagem, por query string (podem ser combinados):

- ?modalidade=remoto (aceita presencial, remoto ou hibrido)
- ?aberta=true (ou false)
- ?salario_min=5000

Exemplo: GET /api/vagas/?modalidade=remoto&aberta=true&salario_min=5000

## Validações

- titulo precisa ter pelo menos 5 caracteres.
- salario precisa ser maior que 0.
- modalidade deve ser Presencial, Remoto ou Híbrido.

## Códigos de erro

| Status | Quando acontece |
|--------|-----------------|
| 400 | Dados inválidos ou filtro com valor inválido |
| 404 | Vaga com id inexistente |
| 405 | Verbo não permitido na rota (ex.: PUT em /api/vagas/) |
| 409 | Tentar encerrar uma vaga que já está encerrada |

## Exemplos de requisição e resposta

### GET /api/vagas/
Resposta (200):
```json
[
  {
    "id": 1,
    "titulo": "Desenvolvedor Python",
    "empresa": "Tech Soluções",
    "descricao": "Atuação com Django e APIs REST.",
    "salario": "8500.00",
    "modalidade": "Remoto",
    "aberta": true,
    "publicada_em": "2026-12-04T19:52:10.123456-03:00"
  }
]
```

### POST /api/vagas/
Requisição:
```json
{
  "titulo": "Desenvolvedor Python",
  "empresa": "Tech Soluções",
  "descricao": "Atuação com Django e APIs REST.",
  "salario": 8500,
  "modalidade": "remoto"
}
```
Resposta (201): mesmo JSON do GET, com `id`, `aberta: true` e `publicada_em` preenchidos.

### GET /api/vagas/1/
Resposta (200): objeto da vaga, igual ao item da listagem.

### PUT /api/vagas/1/
Requisição (todos os campos):
```json
{
  "titulo": "Desenvolvedor Python Pleno",
  "empresa": "Tech Soluções",
  "descricao": "Atuação com Django e APIs REST.",
  "salario": 9500,
  "modalidade": "hibrido",
  "aberta": true
}
```
Resposta (200): vaga atualizada.

### PATCH /api/vagas/1/
Requisição:
```json
{ "salario": 10000 }
```
Resposta (200): vaga atualizada.

### DELETE /api/vagas/1/
Resposta (204): sem corpo.

### POST /api/vagas/1/encerrar/
Resposta (200): vaga com `"aberta": false`.

Se a vaga já estiver encerrada, resposta (409):
```json
{ "detail": "Esta vaga já está encerrada." }
```

### GET /api/vagas/resumo/
Resposta (200):
```json
{
  "total_vagas": 3,
  "vagas_abertas": 2,
  "vagas_encerradas": 1,
  "salario_medio": 7833.33,
  "por_modalidade": { "Remoto": 2, "Presencial": 1 }
}
```

### Exemplo de erro de validação (400)
Requisição: `POST /api/vagas/` com `{ "titulo": "Dev", "salario": 0 }`

```json
{
  "titulo": ["O título da vaga deve ter pelo menos 5 caracteres."],
  "salario": ["O salário deve ser maior que zero."]
}
```
(Também vêm as mensagens dos campos obrigatórios que faltaram.)