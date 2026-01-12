# P99 Scheduler - Agendador de Eventos

## Contexto do Problema

Pra evitar sobrecargas em serviços de terceiros, a squad implementou um agendador de eventos usado durante a verificação do status de renderização de vídeos em um workflow orquestrado com Kafka.

Como o Kafka não permite agendamento de eventos, desenvolvemos um agendador próprio que:
1. Armazena eventos temporariamente em um banco chave/valor em memória (Redis)
2. Um processo em loop busca eventos com agendamento vencido
3. Transforma o agendamento em novo evento no Kafka
4. Remove do banco de agendamentos

Como esse workflow é essencial pro produto, a squad precisa garantir que o serviço suporte **1.000 req/s com P99 de 30ms**.

## Solução Proposta

### Arquitetura

| Componente | Responsabilidade |
|------------|------------------|
| FastAPI | Recebe requisições e agenda no Redis |
| Redis (ZSET) | Armazena eventos ordenados por timestamp |
| RQ Scheduler | Busca eventos vencidos e processa |
| Kafka | Recebe eventos pra continuar o workflow |

### Diagrama

![Diagrama - P99 Scheduler](diagrama/P99Schedule.png)

### Por que Redis ZSET?

Usamos Sorted Set porque:
- `ZADD` é O(log N) - rápido pra inserir
- `ZRANGEBYSCORE` é O(log N + M) - eficiente pra buscar eventos vencidos
- Dados ordenados por timestamp de execução

## Estratégia de Testes de Performance

Pra garantir as premissas de 1000 req/s com P99 < 30ms:

### 1. Teste de Carga com K6

```javascript
import http from 'k6/http';
import { check } from 'k6';

export let options = {
  stages: [
    { duration: '1m', target: 1000 },  // ramp-up
    { duration: '5m', target: 1000 },  // carga nominal
    { duration: '1m', target: 0 },     // ramp-down
  ],
  thresholds: {
    'http_req_duration': ['p(99)<30'],
  },
};

export default function () {
  const payload = JSON.stringify({
    videoId: "video-123",
    delayInSeconds: 10,
    callbackTopic: "video-render-status"
  });

  let res = http.post('http://scheduler-api/schedule', payload);
  check(res, { 'status is 201': (r) => r.status === 201 });
}
```

### 2. Testes que Eu Executaria

| Teste | Objetivo | Como |
|-------|----------|------|
| **Carga nominal** | Validar 1000 req/s com P99 < 30ms | K6 por 10 minutos |
| **Stress test** | Encontrar o limite do sistema | Aumentar carga até quebrar |
| **Soak test** | Validar estabilidade prolongada | 1000 req/s por 2 horas |
| **Spike test** | Comportamento com picos | 500 → 2000 → 500 req/s |

### 3. Métricas a Monitorar

- Latência P50, P90, P95, P99
- Throughput (req/s)
- Taxa de erro
- Uso de CPU/memória do Redis
- Tamanho da ZSET ao longo do tempo
- Drift (diferença entre hora agendada e execução real)

### 4. Critérios de Aceitação

| Métrica | Alvo |
|---------|------|
| P99 Latência | < 30ms |
| Throughput | ≥ 1000 RPS |
| Taxa de erro | < 0.1% |
| Drift | < 100ms |



## 📡 API Endpoints

### Agendar Evento

```http
POST /v1/render/scheduler
Content-Type: application/json

{
  "videoId": "video-123",
  "delayInSeconds": 10,
  "callbackTopic": "video-render-status"
}
```

**Resposta de Sucesso (201):**
```json
{
  "id": "evt_abc123",
  "videoId": "video-123",
  "scheduledAt": "2026-01-11T12:00:10Z",
  "callbackTopic": "video-render-status",
  "status": "scheduled"
}
```

## 🧪 Testes de Carga (K6)

O script abaixo testa a performance do scheduler com carga de 1000 RPS:

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  stages: [
    { duration: '1m', target: 1000 }, // Ramp-up para 1000 RPS
    { duration: '5m', target: 1000 }, // Manter carga nominal
    { duration: '1m', target: 0 },    // Ramp-down
  ],
  thresholds: {
    'http_req_duration': ['p(99)<30'], // Falha o teste se o P99 > 30ms
  },
};

export default function () {
  const payload = JSON.stringify({
    videoId: "video-123",
    delayInSeconds: 10,
    callbackTopic: "video-render-status"
  });

  let res = http.post('http://scheduler-api/schedule', payload);
  check(res, { 'status is 201': (r) => r.status === 201 });
}
```

### Executar Teste

```bash
# Instalar K6
brew install k6  # macOS
# ou
choco install k6 # Windows

# Executar teste de carga
k6 run load-test.js
```

### Resultado Esperado

```
✓ status is 201

checks.........................: 100.00% ✓ 420000 ✗ 0
http_req_duration..............: avg=12ms min=2ms med=10ms max=45ms p(90)=20ms p(99)=28ms
http_reqs......................: 420000  1000.023/s
```

## 📊 Comandos Redis Utilizados

```redis
# Agendar evento (score = timestamp de execução)
ZADD scheduler:events 1736600410 '{"videoId":"video-123","topic":"video-render-status"}'

# Buscar eventos vencidos (score <= agora)
ZRANGEBYSCORE scheduler:events -inf 1736600400

# Remover evento processado
ZREM scheduler:events '{"videoId":"video-123","topic":"video-render-status"}'
```
