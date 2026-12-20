# Registro de testes manuais

Teste	 |Resultado esperado	          |Resultado obtido     	|Situação

Cadastrar empresa com dados válidos (POST)  |HTTP 201	|HTTP 201 Created	   |Aprovado

Cadastrar vaga vinculada a uma empresa existente (POST)   |HTTP 201	  |HTTP 201 Created	    |Aprovado


Listar vagas cadastradas (GET) |HTTP 200 e lista de vagas	|HTTP 200 OK; duas vagas retornadas	|Aprovado

![Cadastro de empresa](imagem-teste/teste3manual2.png)

Consultar vaga por ID (GET)	|HTTP 200	|HTTP 200 OK; vaga de ID 1 retornada	|Aprovado

![Consultar Vaga](imagem-teste/teste3manual3.png)

Atualizar parcialmente uma vaga (PATCH)	|HTTP 200	|HTTP 200 OK; descrição alterada	|Aprovado

![Atualizar](imagem-teste/teste3manual4.png)

Consultar vaga com ID inexistente (GET)	|HTTP 404	|HTTP 404 Not Found 	|Aprovado

![ID](imagem-teste/testeid.png)

Cadastrar vaga com empresa inexistente (POST)|HTTP 400	|HTTP 400; mensagem informando que a empresa não foi encontrada	|Aprovado

![Empresa inválida](imagem-teste/testeempresa.png)

Enviar DELETE para a rota de listagem de vagas	|HTTP 405	|HTTP 405 resultou em Method Not Allowed	|Aprovado

![Delete](imagem-teste/testeDelete.png)

Cadastrar candidatura com vaga e candidato existentes (POST) |HTTP 201	|HTTP 201 Created	|Aprovado

Excluir vaga com candidaturas vinculadas |HTTP 409 Conflict	 |Aprovado	 |Exclusão bloqueada conforme esperado.

![Delete vaga](imagem-teste/teste409.png)

Listar empresas (GET /api/empresas/)	|HTTP 200 — registros exibidos	|Aprovado

Listar candidatos (GET /api/candidatos/)	|HTTP 200 — registros exibidos	|Aprovado

Listar candidaturas (GET /api/candidaturas/)	|HTTP 200 — registros exibidos	|Aprovado

# Login Admin

![Login](imagem-teste/testeadmin.png)

