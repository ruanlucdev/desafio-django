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
## Modelo de Dados

O diagrama completo está disponível em `docs/diagrama-er.mmd`. As entidades e relacionamentos são:

- **Empresa**: `razao_social`, `cnpj` (único, 14 caracteres), `setor`, `site` (opcional).
- **Vaga**: `titulo`, `empresa` (`ForeignKey` para `Empresa` com `PROTECT`), `descricao`, `salario`, `modalidade` (`Presencial`, `Remoto`, `Híbrido`), `aberta` (padrão `true`), `publicada_em`.
- **Candidato**: `nome`, `email` (único), `telefone`, `curriculo_url` (opcional).
- **Candidatura**: `vaga` (`ForeignKey` para `Vaga` com `PROTECT`), `candidato` (`ForeignKey` para `Candidato` com `PROTECT`), `data_candidatura`, `status` (`enviada`, `em_analise`, `entrevista`, `aprovada`, `recusada`), `pretensao_salarial` (opcional), `carta_apresentacao` (opcional). Possui restrição de unicidade para `(vaga, candidato)`.

## Como instalar e rodar

### Docker e Docker Compose (Recomendado)

Requisitos: Docker e Docker Compose.

1. Acesse a pasta do projeto:
```bash
cd desafio-django
```

2. Crie o arquivo `.env` a partir do `.env.example` (e ajuste as senhas se desejar):
```powershell
Copy-Item .env.example .env   # Windows (PowerShell)
```
```bash
cp .env.example .env          # Linux/Mac
```

3. Suba os containers (`db` com MySQL 8.0 e `web` com Django):
```bash
docker compose up -d --build
```

4. Aplique as migrações do banco de dados:
```bash
docker compose exec web python manage.py migrate
```

5. (Opcional) Crie um superusuário para acessar o Django Admin:
```bash
docker compose exec web python manage.py createsuperuser
```

6. Para rodar os testes automatizados:
```bash
docker compose exec web python manage.py test
```
> O script `docker/init/01-grant-test-db.sh` concede automaticamente permissões ao usuário configurado no banco `test_<MYSQL_DATABASE>` durante a inicialização do container MySQL, permitindo a execução do `manage.py test`.

### Endereços disponíveis

- **API Raiz (Browsable API):** http://127.0.0.1:8000/api/
- **Empresas:** http://127.0.0.1:8000/api/empresas/
- **Vagas:** http://127.0.0.1:8000/api/vagas/
- **Resumo de Vagas:** http://127.0.0.1:8000/api/vagas/resumo/
- **Candidatos:** http://127.0.0.1:8000/api/candidatos/
- **Candidaturas:** http://127.0.0.1:8000/api/candidaturas/
- **Admin:** http://127.0.0.1:8000/admin/


## Endpoints

### Empresas

| Verbo  | Rota                   | Descrição                         | Status |
|--------|------------------------|-----------------------------------|--------|
| GET    | `/api/empresas/`       | Lista as empresas                 | 200    |
| POST   | `/api/empresas/`       | Cadastra uma empresa              | 201    |
| GET    | `/api/empresas/<id>/`  | Detalha uma empresa               | 200    |
| PUT    | `/api/empresas/<id>/`  | Substitui uma empresa             | 200    |
| PATCH  | `/api/empresas/<id>/`  | Atualiza uma empresa parcialmente | 200    |
| DELETE | `/api/empresas/<id>/`  | Remove uma empresa (se sem vagas) | 204    |

### Candidatos

| Verbo  | Rota                     | Descrição                                 | Status |
|--------|--------------------------|-------------------------------------------|--------|
| GET    | `/api/candidatos/`       | Lista os candidatos                       | 200    |
| POST   | `/api/candidatos/`       | Cadastra um candidato                     | 201    |
| GET    | `/api/candidatos/<id>/`  | Detalha um candidato                      | 200    |
| PUT    | `/api/candidatos/<id>/`  | Substitui um candidato                    | 200    |
| PATCH  | `/api/candidatos/<id>/`  | Atualiza um candidato parcialmente        | 200    |
| DELETE | `/api/candidatos/<id>/`  | Remove um candidato (se sem candidaturas) | 204    |

### Vagas

| Verbo  | Rota                         | Descrição                               | Status |
|--------|------------------------------|-----------------------------------------|--------|
| GET    | `/api/vagas/`                | Lista as vagas (aceita filtros)         | 200    |
| POST   | `/api/vagas/`                | Cria uma vaga                           | 201    |
| GET    | `/api/vagas/<id>/`           | Detalha uma vaga                        | 200    |
| PUT    | `/api/vagas/<id>/`           | Substitui uma vaga                      | 200    |
| PATCH  | `/api/vagas/<id>/`           | Altera uma vaga parcialmente            | 200    |
| DELETE | `/api/vagas/<id>/`           | Remove uma vaga (se sem candidaturas)   | 204    |
| POST   | `/api/vagas/<id>/encerrar/`  | Encerra a vaga (`aberta=false`)         | 200    |
| GET    | `/api/vagas/resumo/`         | Resumo com totais e salário médio       | 200    |

### Candidaturas

| Verbo  | Rota                       | Descrição                              | Status |
|--------|----------------------------|----------------------------------------|--------|
| GET    | `/api/candidaturas/`       | Lista as candidaturas                  | 200    |
| POST   | `/api/candidaturas/`       | Registra uma candidatura               | 201    |
| GET    | `/api/candidaturas/<id>/`  | Detalha uma candidatura                | 200    |
| PUT    | `/api/candidaturas/<id>/`  | Substitui uma candidatura              | 200    |
| PATCH  | `/api/candidaturas/<id>/`  | Atualiza uma candidatura parcialmente  | 200    |
| DELETE | `/api/candidaturas/<id>/`  | Remove uma candidatura                 | 204    |

As rotas principais utilizam `ModelViewSet` com `DefaultRouter`. A rota `/api/vagas/resumo/` é auxiliar e implementada com `APIView`.

## Filtros (em `GET /api/vagas/`)

Na listagem de vagas, os filtros por query string podem ser combinados:

- `?empresa=<id>` — filtra pelo ID inteiro da empresa (ex.: `?empresa=1`).
- `?modalidade=<valor>` — aceita `presencial`, `remoto`, `hibrido` ou `híbrido` (case-insensitive).
- `?aberta=<valor>` — aceita `true`/`1`/`sim` ou `false`/`0`/`nao`/`não`.
- `?salario_min=<valor>` — retorna vagas com salário maior ou igual ao valor informado (ex.: `?salario_min=5000`).

Exemplo: `GET /api/vagas/?empresa=1&modalidade=remoto&aberta=true&salario_min=5000`

## Validações e Regras de Negócio

- **Empresa**:
  - `razao_social`, `cnpj` (único, até 14 caracteres) e `setor` são obrigatórios; `site` é opcional.
  - Não pode ser excluída se houver vagas vinculadas (`409 Conflict`).
- **Candidato**:
  - `nome`, `email` (único) e `telefone` são obrigatórios; `curriculo_url` é opcional.
  - Não pode ser excluído se houver candidaturas vinculadas (`409 Conflict`).
- **Vaga**:
  - `titulo` precisa ter pelo menos 5 caracteres (espaços nas extremidades são removidos antes da validação).
  - `empresa` deve ser o ID de uma empresa existente.
  - `salario` precisa ser maior que zero (`> 0`).
  - `modalidade` deve ser `Presencial`, `Remoto` ou `Híbrido` (aceita variações sem acento/minúsculas na entrada e normaliza automaticamente).
  - `id` e `publicada_em` são somente leitura.
  - Não pode ser excluída se houver candidaturas vinculadas (`409 Conflict`).
- **Candidatura**:
  - `vaga` e `candidato` devem existir, e um candidato não pode se candidatar mais de uma vez à mesma vaga.
  - `status` aceita: `enviada` (padrão), `em_analise`, `entrevista`, `aprovada` ou `recusada`.
  - `pretensao_salarial`, quando informada, deve ser maior que zero (`> 0`).
  - `id` e `data_candidatura` são somente leitura.

## Códigos de erro

| Status | Quando acontece |
|--------|-----------------|
| 400 | Dados inválidos, violação de unicidade, ID de relacionamento inexistente ou filtro com valor inválido |
| 404 | Registro com `id` inexistente |
| 405 | Verbo HTTP não permitido na rota (ex.: `PUT` em `/api/vagas/`, `GET` em `/api/vagas/<id>/encerrar/`) |
| 409 | Tentar encerrar uma vaga que já está encerrada, ou tentar excluir empresa/vaga/candidato com registros dependentes |

## Exemplos de requisição e resposta

### POST /api/empresas/
Requisição:
```json
{
  "razao_social": "Tech Soluções Ltda",
  "cnpj": "12345678000190",
  "setor": "Tecnologia",
  "site": "https://techsolucoes.example.com"
}
```
Resposta (201):
```json
{
  "id": 1,
  "razao_social": "Tech Soluções Ltda",
  "cnpj": "12345678000190",
  "setor": "Tecnologia",
  "site": "https://techsolucoes.example.com"
}
```

### POST /api/candidatos/
Requisição:
```json
{
  "nome": "Ana Silva",
  "email": "ana.silva@example.com",
  "telefone": "11999998888",
  "curriculo_url": "https://example.com/cv-ana.pdf"
}
```
Resposta (201):
```json
{
  "id": 1,
  "nome": "Ana Silva",
  "email": "ana.silva@example.com",
  "telefone": "11999998888",
  "curriculo_url": "https://example.com/cv-ana.pdf"
}
```

### GET /api/vagas/
Resposta (200):
```json
[
  {
    "id": 1,
    "titulo": "Desenvolvedor Python",
    "empresa": 1,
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
  "empresa": 1,
  "descricao": "Atuação com Django e APIs REST.",
  "salario": 8500,
  "modalidade": "remoto"
}
```
Resposta (201): mesmo JSON do `GET`, com `id`, `modalidade: "Remoto"`, `aberta: true` e `publicada_em` preenchidos.

### GET /api/vagas/1/
Resposta (200): objeto da vaga, igual ao item da listagem.

### PUT /api/vagas/1/
Requisição (todos os campos obrigatórios):
```json
{
  "titulo": "Desenvolvedor Python Pleno",
  "empresa": 1,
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

Se houver candidaturas vinculadas, resposta (409):
```json
{ "detail": "Não é possível excluir esta vaga porque ela possui candidaturas vinculadas." }
```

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

### POST /api/candidaturas/
Requisição:
```json
{
  "vaga": 1,
  "candidato": 1,
  "pretensao_salarial": 9000,
  "carta_apresentacao": "Tenho experiência com Django e DRF."
}
```
Resposta (201):
```json
{
  "id": 1,
  "vaga": 1,
  "candidato": 1,
  "data_candidatura": "2026-12-14T21:00:00.123456-03:00",
  "status": "enviada",
  "pretensao_salarial": "9000.00",
  "carta_apresentacao": "Tenho experiência com Django e DRF."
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
(Também retornam as mensagens dos campos obrigatórios ausentes, como `empresa`, `descricao` e `modalidade`.)
