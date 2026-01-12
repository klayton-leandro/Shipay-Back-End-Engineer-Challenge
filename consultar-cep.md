# Validador de Cadastro - Consulta CEP

## Contexto do Problema

A squad precisa desenvolver um serviço de validação de cadastro de clientes. Ao informar o CNPJ e o CEP, o sistema consulta duas APIs de terceiros: a primeira retorna informações da empresa pelo CNPJ, e a segunda retorna detalhes do endereço pelo CEP.

Com os resultados das duas APIs, comparamos o endereço cadastrado da empresa (obtido pelo CNPJ) com o endereço da consulta de CEP, verificando se UF, cidade e logradouro coincidem. Se bater, retornamos HTTP 200. Se não, HTTP 404.

Como esse serviço é essencial pros cadastros, a solução precisa ser resiliente: retry automático em caso de falha e chaveamento entre dois provedores de CEP (um padrão e um fallback após N tentativas). Mesmo dependendo de APIs externas, a resposta deve ser síncrona.

## Solução Proposta

### Arquitetura

| Componente | Responsabilidade |
|------------|------------------|
| Controller | Recebe a requisição e orquestra a resposta |
| ValidadorCadastroService | Consulta APIs, normaliza e compara endereços |
| API CNPJ | Retorna dados cadastrais da empresa |
| BrasilApi | Provedor primário de CEP |
| ViaCepApi | Provedor secundário (fallback) |

### Diagrama

![Diagrama - Consultar CEP](diagrama/ConsultarCEP.png)

### Fluxo Principal

1. Cliente envia `POST /validar` com CNPJ e CEP
2. Service consulta a API CNPJ pra pegar o endereço da empresa
3. Service consulta o CEP no BrasilApi
4. Normaliza os dois endereços (remove acentos, padroniza abreviações)
5. Compara UF, cidade e logradouro
6. Retorna `HTTP 200` se coincidir, `HTTP 404` se divergir

### Mecanismo de Resiliência

Pra garantir disponibilidade na consulta de CEP:

1. Tenta BrasilApi (provedor primário)
2. Se falhar (timeout/5xx), faz retry com backoff exponencial
3. Após N tentativas sem sucesso, chama ViaCepApi (fallback)
4. Se o fallback também falhar, retorna erro pro cliente

### Design Patterns Utilizados

- **Circuit Breaker**: evita chamadas repetidas pra um serviço que já está falhando
- **Retry com Backoff**: espera progressiva entre tentativas
- **Adapter**: normaliza a interface dos diferentes provedores de CEP
- **Strategy**: permite trocar o provedor de CEP em runtime