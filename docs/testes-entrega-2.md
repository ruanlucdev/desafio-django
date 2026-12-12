# Relatorio de testes - Entrega 2

## Objetivo

Registrar os testes de qualidade da API de vagas após a inclusão de Empresa, Candidato e Candidatura e a migração do banco para MySQL 8.0 em Docker.

## Como executar os testes automatizados

Com o ambiente virtual ativado, as dependências instaladas e o banco MySQL do Docker em execução:

```bash
python manage.py test vagas
```

Para executar toda a suíte do projeto:

```bash
python manage.py test
```

## Cenários cobertos pela suíte

| Área | Cenário | Resultado esperado |
|---|---|---:|
| Vagas | Listar, criar, detalhar, atualizar e excluir | 200, 201 e 204 conforme operação |
| Vagas | Título curto, salário inválido ou modalidade inválida | 400 |
| Vagas | Empresa informada não existe | 400 |
| Vagas | Filtrar por empresa | 200 e somente vagas relacionadas |
| Vagas | ID inexistente | 404 |
| Vagas | Método não permitido | 405 |
| Vagas | Encerrar vaga aberta | 200 |
| Vagas | Encerrar vaga já encerrada | 409 |
| Vagas | Excluir vaga com candidaturas | 409 |
| Empresas | CRUD | 200, 201 e 204 conforme operação |
| Empresas | CNPJ duplicado | 400 |
| Empresas | Excluir empresa vinculada a vaga | 409 |
| Candidatos | CRUD | 200, 201 e 204 conforme operação |
| Candidatos | E-mail duplicado | 400 |
| Candidatos | Excluir candidato com candidatura | 409 |
| Candidaturas | CRUD | 200, 201 e 204 conforme operação |
| Candidaturas | Vaga ou candidato inexistente | 400 |
| Candidaturas | Repetir candidatura para o mesmo par vaga/candidato | 400 |
| Candidaturas | Status inválido | 400 |
| Todos os recursos | ID inexistente | 404 |
| Todos os recursos | Método não permitido | 405 |


## Registro da execução

| Verificação | Resultado observado | Situação | Observações |
|---|---|---|---|
| `docker compose up -d` | Contêineres iniciados | Aprovado | Executado com `sudo docker compose up -d`. |
| `docker compose ps` mostra o serviço `db` saudável | `db`: Up (healthy); `web`: Up | Aprovado | MySQL 8.0 em execução. |
| `python manage.py migrate` | Todas as migrações aplicadas com sucesso | Aprovado | Executado no contêiner `web`, utilizando MySQL. |
| `python manage.py makemigrations --check` | No changes detected | Aprovado | Nenhuma migração pendente de criação. |
| `python manage.py showmigrations` | Todas as migrações marcadas com `[X]` | Aprovado | Confirma que as migrações foram aplicadas. |
| `python manage.py test vagas` | 32 testes executados; todos aprovados | Aprovado | Executado dentro do contêiner `web`. |
| `python manage.py test` | A preencher | Pendente | Suíte completa ainda não executada. |
| Inicialização do servidor | Contêiner `web` em execução | Aprovado | Confirmada pelo Docker. |
| Clone limpo seguindo o README | A preencher | Pendente | |



## Procedimento de clone limpo

Executar em outra pasta, sem reutilizar o ambiente virtual nem o banco de dados de desenvolvimento:

```bash
git clone https://github.com/ruanlucdev/desafio-django.git
cd desafio-django
cp .env.example .env
```

Conferir os valores locais do `.env` e garantir que não sejam enviados ao Git. Depois:

```bash
docker compose up -d
# aguardar o healthcheck do MySQL ficar healthy
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py makemigrations --check
python manage.py test
python manage.py createsuperuser
python manage.py runserver
```

Se o README orientar a executar a aplicação dentro do container `web`, seguir os comandos equivalentes documentados pelo grupo. O teste de clone limpo deve seguir o README publicado, sem etapas improvisadas.

## Registro de falhas

Para cada falha encontrada, registrar:

- endpoint ou comando executado;
- dados enviados (sem senhas ou segredos);
- status ou resultado esperado;
- status ou resultado observado;
- mensagem de erro relevante;
- responsável pela correção e situação após novo teste.

| Data | Teste/falha | Esperado | Obtido | Responsável | Situação |
|---|---|---|---|---|---|
| A preencher | | | | | |

## Observações identificadas na revisão inicial do código

- A suíte anterior já cobria parte do CRUD de vagas, validações, filtros, resumo e erros HTTP. Os novos testes ampliam a cobertura para Empresa, Candidato, Candidatura e relacionamentos.
- O README incluído no snapshot ainda apresenta instruções antigas de SQLite/execução local e não descreve o fluxo obrigatório de Docker/MySQL. A pessoa responsável pela documentação/integração deve atualizá-lo antes do teste de clone limpo.
- O arquivo `.env.example` usa valores ilustrativos. Cada integrante deve criar seu `.env` local e não versioná-lo.
- A execução dos testes contra MySQL e o clone limpo ainda precisa ser realizada no ambiente do grupo; este documento não afirma que essas verificações já passaram.
