# Code Review - Anti-Patterns

Dei uma olhada no código e separei alguns pontos que precisamos conversar antes de subir pra produção.

Referência do código: [anti_patterns/src](https://github.com/shipay-pag/tech-challenges/tree/master/back_end/waimea/anti_patterns/src)

---

## 1. SQL Injection

**Ref:** [middlewares/tools.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/middlewares/tools.py)

Cara, esse aqui é sério. Tá usando f-string direto na query SQL, isso abre brecha pra SQL Injection.

```python
# Tá assim:
return await session.execute(f'SELECT access_key FROM secrets WHERE id = {id} LIMIT 1')

# Tem que usar parâmetros:
return await session.execute(
    text('SELECT access_key FROM secrets WHERE id = :id LIMIT 1'),
    {'id': id}
)
```

O mesmo problema aparece nos métodos `get_role_by_entity_type` e `get_claims_by_user_id`.

---

## 2. Classe fazendo coisa demais

**Ref:** [middlewares/tools.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/middlewares/tools.py)

A classe `Tools` tá fazendo muita coisa que não tem relação entre si: manda mensagem, busca secrets, valida CNPJ... E ainda herda de `SqlRepository` sem necessidade em alguns métodos.

Sugiro quebrar em classes menores, tipo um `NotificationService` pra mensagens, um `CNPJValidator` pra validação (que nem precisa de banco), etc.

---

## 3. Credencial no código

**Ref:** [config.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/config.py)

Tem uma string de conexão com usuário e senha como valor default:

```python
POSTGRES_DATABASE_URL = getenv(
    'ASYNC_POSTGRES_DATABASE_URL', 'postgresql+asyncpg://sem:senha@localhost:5432/monte_de_dados')
```
E um grande ponto as credenciais expostas podem causar um grande estrago ou seja
Se o desenvolvedor responsavel espor esse projeto de uma forma acidental  ou ate mesmo ter um vazamento 
das credenciais de qualquer outro desenvolvedor com as permissoes desse repositorio estariamos completamente prejudicados.

---

## 4. selectinload usado errado

**Ref:** [endpoints/registration/repository.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/endpoints/registration/repository.py)

O `selectinload` serve pra eager loading de relacionamentos, não de colunas simples. Tá usando em `id`, `name`, `email` que são colunas escalares.

```python
# Isso aqui não faz sentido:
selectinload(self.model.id).selectinload(Customers.id)
```

É só remover esses options.

---

## 5. Parâmetro errado na injeção de dependência

**Ref:** [infrastructure/containers.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/infrastructure/containers.py)

Aqui tá passando `sql_repository` mas o construtor do `RegistrationService` espera `repository`:

```python
# containers.py
registration_service = providers.Factory(RegistrationService, sql_repository=registration_repository)

# service.py espera:
def __init__(self, repository: RegistrationRepository)
```

Só trocar pra `repository=registration_repository`.

---

## 6. Provider errado no controller

**Ref:** [endpoints/registration/controllers.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/endpoints/registration/controllers.py)

O controller espera um `Orchestrator` mas tá injetando `registration_service`:

```python
orchestrator: Orchestrator = Depends(Provide[Container.registration_service])  # deveria ser registration_orchestrator
```

---

## 7. Stacktrace exposto pro cliente

**Ref:** [middlewares/exception_handler.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/middlewares/exception_handler.py)

O middleware tá retornando o stacktrace completo pro cliente. Em produção isso pode vazar informação sensível da arquitetura.

```python
content_error = f'Exception: {exception} - StackTrace: {trace}'
return JSONResponse(status_code=500, content=content_error)
```

Melhor logar internamente e retornar uma mensagem genérica tipo "Internal server error".

---

## 8. Typo no nome do método

**Ref:** [middlewares/tools.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/middlewares/tools.py)

O método tá escrito `cnpf_has_its_format_validated` (com F), deveria ser `cnpj`.

---

## 9. Falta await

**Ref:** [middlewares/tools.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/middlewares/tools.py)

No método `get_claims_by_user_id` falta `await` em duas chamadas:

```python
entity_type = session.execute(...)  # falta await
role_id = self.get_role_by_entity_type(entity_type=entity_type)  # falta await
```

---

## 10. Tipo de retorno errado

**Ref:** [endpoints/registration/repository.py](https://github.com/shipay-pag/tech-challenges/blob/master/back_end/waimea/anti_patterns/src/endpoints/registration/repository.py)

O método `get_customer` declara que retorna `bool` mas na real retorna um objeto `Customers`:

```python
async def get_customer(self, params) -> bool:  # deveria ser Optional[Customers]
```

---
