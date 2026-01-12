# Rocket - Sistema de Lançamentos

## Contexto do Problema

Foi solicitada a criação de um relatório que mostre a utilização do serviço de lançamentos separados por cliente em um intervalo de 30 dias. A premissa é evitar qualquer impacto no fluxo de execução do endpoint de lançamentos, já que esse é o principal produto da empresa.

O time propôs utilizar apenas as requisições em comum com o serviço atual e armazenar os dados necessários pro relatório em uma base de dados paralela. O ponto crítico: se o workflow de armazenamento dos dados de relatório falhar, ele não deve impactar o serviço de lançamentos.

## Solução Proposta

A solução usa arquitetura orientada a eventos pra desacoplar o serviço principal do processamento de relatórios. Assim, falhas no serviço secundário não afetam a operação principal.

### Arquitetura

| Componente | Responsabilidade |
|------------|------------------|
| Cliente | Envia requisições de lançamento |
| API Lançamentos | Processa os lançamentos e publica eventos |
| Message Broker | Gerencia a fila de mensagens (RabbitMQ/Kafka) |
| Worker Relatórios | Consome eventos e grava na base de relatórios |
| Base Relatórios | Base paralela pros dados de relatório |

### Diagrama

![Diagrama - Rocket Launch](diagrama/RocketLaunch.png)

### Fluxo Principal

1. Cliente envia `POST /v1/rocket/launch`
2. API processa o lançamento normalmente
3. API publica evento `RocketLaunched` no Broker (fire-and-forget)
4. Retorna `201 Created` pro cliente
5. Worker consome o evento e grava na base de relatórios

### Garantia de Não-Impacto

Se o Worker ou a base de relatórios estiver fora:

1. API continua processando lançamentos normalmente
2. Eventos ficam retidos na fila do Broker
3. Quando o Worker voltar, processa o backlog
4. Nenhum dado é perdido

### Design Patterns Utilizados

- **Event-Driven Architecture**: desacopla produtor e consumidor
- **Fire-and-Forget**: API não espera confirmação do Worker
- **Message Queue**: garante persistência e entrega dos eventos
- **CQRS**: separa a escrita (lançamentos) da leitura (relatórios)