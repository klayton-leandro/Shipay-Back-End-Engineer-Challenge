# 🚀 Shipay Back-End Engineer Challenge

> **Candidato:** Klayton Leandro Matos de Paula
> **Data:** Janeiro de 2026

---

## 📋 Sumário

Este repositório contém as respostas para o desafio técnico de Back-End Engineer da Shipay. Cada questão foi abordada com detalhamento técnico, diagramas e, quando aplicável, código funcional.

| # | Questão | Documento | Status |
|---|---------|-----------|--------|
| 1 | [Serviço de Validação de Cadastro (CNPJ/CEP)](#questão-1---serviço-de-validação-de-cadastro-cnpjcep) | [consultar-cep.md](consultar-cep.md) | ✅ |
| 2 | [Relatório de Lançamento de Foguetes](#questão-2---relatório-de-lançamento-de-foguetes) | [rocket.md](rocket.md) | ✅ |
| 3 | [Agendador de Eventos P99](#questão-3---agendador-de-eventos-p99) | [p99-scheduler.md](p99-scheduler.md) | ✅ |
| 4 | [Revisão de Anti-Patterns](#questão-4---revisão-de-anti-patterns) | [anti-patterns-review.md](anti-patterns-review.md) | ✅ |
| 5 | [API REST - Criar Usuário](#questão-5---api-rest-para-criação-de-usuário) | [main.py](main.py) | ✅ |
| 6 | [Code Review - Bot de Exportação](#questão-6---code-review-do-bot-de-exportação) | [bot-code-review.md](bot-code-review.md) | ✅ |
| 7 | [Design Patterns - Normalização de Serviços](#questão-7---design-patterns-para-normalização-de-serviços) | [design-patterns-choice.md](design-patterns-choice.md) | ✅ |

---

## Questão 1 - Serviço de Validação de Cadastro (CNPJ/CEP)

📄 **Documento:** [consultar-cep.md](consultar-cep.md)  
📊 **Diagrama:** [ConsultarCEP.png](diagrama/ConsultarCEP.png)

### Resumo

Desenvolvimento de um serviço de validação de cadastro de clientes que:

- Consulta API de CNPJ para obter dados da empresa
- Consulta API de CEP para obter dados do endereço
- Compara os endereços e retorna `HTTP 200` (match) ou `HTTP 404` (não encontrado)
- Implementa **retentativas automáticas** em caso de falhas
- Realiza **chaveamento automático** entre provedores de CEP (failover)

### Tecnologias e Patterns Utilizados

- **Circuit Breaker Pattern** - Para controle de falhas
- **Retry Pattern** - Retentativas com backoff exponencial
- **Fallback Pattern** - Chaveamento entre provedores
- **Adapter Pattern** - Abstração dos provedores de CEP

---

## Questão 2 - Relatório de Lançamento de Foguetes

📄 **Documento:** [rocket.md](rocket.md)  
📊 **Diagrama:** [RocketLaunch.png](diagrama/RocketLaunch.png)

### Resumo

Solução para geração de relatório de utilização do serviço de lançamentos de foguetes sem impactar o fluxo principal:

- Armazenamento de dados em **base paralela**
- Processamento **assíncrono** para não bloquear o serviço principal
- Isolamento de falhas (fail-safe)

### Tecnologias e Patterns Utilizados

- **Event-Driven Architecture** - Desacoplamento via eventos
- **CQRS Pattern** - Separação de leitura/escrita
- **Outbox Pattern** - Garantia de consistência eventual
- **Fire and Forget** - Processamento assíncrono não bloqueante

---

## Questão 3 - Agendador de Eventos P99

📄 **Documento:** [p99-scheduler.md](p99-scheduler.md)  
📊 **Diagrama:** [P99Schedule.png](diagrama/P99Schedule.png)

### Resumo

Estratégia de testes para garantir que o agendador de eventos suporte:

- **1.000 requisições por segundo**
- **P99 de 30ms de latência**

### Tipos de Testes Propostos

| Teste | Ferramenta | Objetivo |
|-------|------------|----------|
| Carga | k6, Locust | Validar throughput |
| Stress | Gatling | Encontrar limite do sistema |
| Soak | Artillery | Estabilidade prolongada |
| Spike | k6 | Comportamento sob picos |
| Latência | wrk, hey | Medir P50, P95, P99 |

---

## Questão 4 - Revisão de Anti-Patterns

📄 **Documento:** [anti-patterns-review.md](anti-patterns-review.md)

### Resumo

Mentoria de desenvolvedor júnior com identificação de anti-patterns no código, incluindo:

- God Class / God Method
- Hard-coded values
- Falta de tratamento de exceções
- Acoplamento forte
- Violação de princípios SOLID
- Entre outros...

---

## Questão 5 - API REST para Criação de Usuário

📄 **Código:** [main.py](main.py)  
🧪 **Testes HTTP:** [users.http](users.http)

### Resumo

API REST em Python (FastAPI) para criação de usuários com:

- Campos obrigatórios: `name`, `email`, `role`
- Campo opcional: `password` (gerado automaticamente se não informado)

### Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| `POST` | `/users` | Cria novo usuário |
| `GET` | `/users` | Lista todos os usuários |
| `GET` | `/users/{id}` | Busca usuário por ID |

### Como Executar

```bash
# Instalar dependências
pip install fastapi uvicorn pydantic[email]

# Executar servidor
uvicorn main:app --reload

# Acessar documentação interativa
# http://localhost:8000/docs
```

### Exemplo de Requisição

```json
POST /users
{
  "name": "João Silva",
  "email": "joao@example.com",
  "role": "admin",
  "password": "senha123"  // opcional
}
```

---

## Questão 6 - Code Review do Bot de Exportação

📄 **Documento:** [bot-code-review.md](bot-code-review.md)

### Resumo

Revisão de código do robô/rotina de exportação de dados da tabela `users`, com anotações sobre:

- Problemas de segurança
- Problemas de performance
- Boas práticas não seguidas
- Sugestões de melhorias

---

## Questão 7 - Design Patterns para Normalização de Serviços

📄 **Documento:** [design-patterns-choice.md](design-patterns-choice.md)

### Resumo

Escolha e justificativa do Design Pattern para normalizar interfaces de serviços de terceiros (e-mail, SMS, etc.).

### Pattern Escolhido: Adapter

O **Adapter Pattern** foi escolhido pela sua simplicidade e flexibilidade em integrar diferentes provedores sem impactar o código existente. Principais vantagens:

- Facilidade de manutenção e refatoração
- Integração transparente de novos provedores
- Isolamento de mudanças em código legado
- Simplificação de testes unitários

---

## 📁 Estrutura do Projeto

```
Shipay-Back-End-Engineer-Challenge/
├── README.md                    # Este arquivo (índice principal)
├── main.py                      # API REST - Questão 5
├── users.http                   # Testes HTTP para a API
├── consultar-cep.md             # Questão 1 - Validação CNPJ/CEP
├── rocket.md                    # Questão 2 - Relatório de Foguetes
├── p99-scheduler.md             # Questão 3 - Testes P99
├── anti-patterns-review.md      # Questão 4 - Anti-Patterns
├── bot-code-review.md           # Questão 6 - Code Review
├── design-patterns-choice.md    # Questão 7 - Design Patterns
└── diagrama/
    ├── ConsultarCEP.png         # Diagrama Questão 1
    ├── RocketLaunch.png         # Diagrama Questão 2
    └── P99Schedule.png          # Diagrama Questão 3
```

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+**
- **FastAPI** - Framework web assíncrono
- **Pydantic** - Validação de dados
- **SQLite** - Banco de dados
- **Uvicorn** - Servidor ASGI

---

## 📞 Contato

Em caso de dúvidas sobre as soluções apresentadas, estou à disposição para esclarecimentos.

---

> *"A simplicidade é a sofisticação máxima."* - Leonardo da Vinci
