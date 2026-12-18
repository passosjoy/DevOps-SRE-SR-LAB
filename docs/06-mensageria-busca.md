# 06 — Kafka, RabbitMQ e Elasticsearch (visão prática)

Este módulo dá uma base operacional para sustentar esses componentes (a vaga pede "apoio na evolução").

## Kafka (conceitos)
- **Topic**: categoria de mensagens; dividido em **partitions**.
- **Producer / Consumer**: publica / consome.
- **Consumer group**: escala consumo; cada partição é lida por 1 consumer no grupo.
- **Offset**: posição do consumer; **lag** = atraso.
- **Retenção**: por tempo/tamanho.
- Problemas comuns: consumer lag, rebalance, partições insuficientes, broker indisponível.

## RabbitMQ (conceitos)
- **Exchange** roteia mensagens para **queues** via **bindings**.
- Tipos: direct, topic, fanout, headers.
- **Ack/Nack**: confirmação de processamento.
- **DLQ** (dead-letter queue): mensagens que falharam repetidamente.
- Problemas comuns: fila crescendo, consumers lentos, mensagens não-ackadas, memory/disk alarm.

## Elasticsearch (conceitos)
- **Index**: coleção de documentos; dividido em **shards** (primários/réplicas).
- **Mapping**: esquema dos campos.
- Cluster health: green/yellow/red.
- Problemas comuns: shards unassigned, heap alta, disco cheio, queries lentas.

## Para que serve (em uma frase)
- **Kafka**: log distribuído de **eventos**. Você publica fatos e cada consumidor lê no seu ritmo, com a opção de **reprocessar** (offset). Brilha em streaming, alto volume e quando vários times precisam ler o mesmo evento.
- **RabbitMQ**: broker de **filas** com roteamento flexível. A mensagem normalmente é **removida após o ack**. Brilha em tarefas/commands, retry e DLQ.
- **Elasticsearch**: mecanismo de **busca** e analytics sobre documentos JSON. Não é fila: é um índice para consulta (busca textual, agregações, logs).

| Critério | Kafka | RabbitMQ | Elasticsearch |
|---|---|---|---|
| Modelo | log append-only (pull) | fila (push) | índice invertido |
| Mensagem após consumo | fica retida pela política de retenção | removida no `ack` | documento permanece |
| Reprocessar | sim (reset de offset) | não (só com requeue) | não se aplica |
| Ordem | garantida por partição | por fila (com concorrência) | não se aplica |
| Uso típico | eventos, streaming, auditoria | tarefas, retry, DLQ | busca, logs, dashboards |

> Regra de bolso: "vários consumidores precisam ler o mesmo evento e talvez reprocessar" → **Kafka**. "uma tarefa precisa ser executada por um worker, com retry/DLQ" → **RabbitMQ**. "preciso buscar texto/agregar dados" → **Elasticsearch**.

## Seu app está ligado a eles?

**Não.** Hoje o `sre-lab-app` é só HTTP (`app/src/index.js` não tem cliente de Kafka nem de RabbitMQ). Os Deployments de `k8s/data/` são infraestrutura de laboratório, independentes da aplicação. Para ligar de verdade faltam 4 coisas:

1. **Biblioteca no app**: `kafkajs` (Kafka) e/ou `amqplib` (RabbitMQ) no `app/package.json`.
2. **Endereço via env/DNS do cluster**:
   ```yaml
   env:
     - name: KAFKA_BROKERS
       value: "kafka.sre-lab.svc.cluster.local:9092"
     - name: RABBITMQ_URL
       value: "amqp://lab:lab123@rabbitmq.sre-lab.svc.cluster.local:5672"
   ```
   (em produção, credenciais via Secret, nunca em texto puro)
3. **NetworkPolicy**: o app precisa de egress liberado para 9092/5672/9200 — ver `k8s/security/networkpolicy.yaml`. Sem isso o sintoma é **timeout** (foi o que aconteceu no lab antes do ajuste).
4. **Código de producer/consumer** (exemplos mínimos):

   ```js
   // Kafka - producer (kafkajs)
   const { Kafka } = require('kafkajs');
   const kafka = new Kafka({ clientId: 'sre-lab-app', brokers: [process.env.KAFKA_BROKERS] });
   const producer = kafka.producer();
   await producer.connect();
   await producer.send({ topic: 'pedidos', messages: [{ key: 'cliente1', value: JSON.stringify({ id: 1 }) }] });

   // Kafka - consumer
   const consumer = kafka.consumer({ groupId: 'sre-lab-app' });
   await consumer.connect();
   await consumer.subscribe({ topic: 'pedidos', fromBeginning: true });
   await consumer.run({ eachMessage: async ({ message }) => console.log(message.value.toString()) });
   ```

   ```js
   // RabbitMQ (amqplib)
   const amqp = require('amqplib');
   const conn = await amqp.connect(process.env.RABBITMQ_URL);
   const ch = await conn.createChannel();
   await ch.assertQueue('pedidos', { durable: true });
   ch.sendToQueue('pedidos', Buffer.from(JSON.stringify({ id: 1 })), { persistent: true });
   ```

> A imagem atual não tem essas libs e roda com `readOnlyRootFilesystem`; ao adicionar dependências, rebuild + `kind load docker-image` (ou push no registry) e novo deploy.

## Manifests de estudo
- `k8s/data/kafka-dev.yaml` (dev single-node, KRaft)
- `k8s/data/rabbitmq-dev.yaml`
- `k8s/data/elasticsearch-dev.yaml`

> São manifests **apenas para laboratório local** (single node, sem persistência robusta). Não usar em produção.

### Kafka: `ImagePullBackOff` com `bitnami/kafka:3.7`

A tag `bitnami/kafka:3.7` não existe mais no Docker Hub (retorna `not found`), então o pod fica em `ImagePullBackOff`. O manifest do lab foi atualizado para a imagem oficial `apache/kafka:3.7.0`.

Diferenças ao trocar Bitnami → Apache:
- variáveis de ambiente perdem o prefixo `CFG`: `KAFKA_CFG_NODE_ID` → `KAFKA_NODE_ID`, `KAFKA_CFG_PROCESS_ROLES` → `KAFKA_PROCESS_ROLES`, etc.;
- em single node, configure `KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1`, `KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1` e `KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1` para os tópicos internos não falharem.

```bash
kubectl -n sre-lab apply -f k8s/data/kafka-dev.yaml
kubectl -n sre-lab rollout status deploy/kafka
kubectl -n sre-lab exec deploy/kafka -- /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list
```

## Kafka: criar tópico, produzir, consumir e medir lag (passo a passo)

Todos os comandos abaixo foram executados no cluster `cka` (namespace `sre-lab`). Dentro do pod, o Kafka escuta em `localhost:9092`; de outro pod, use `kafka.sre-lab.svc.cluster.local:9092`.

```bash
# 1) Tópico com 3 partições (single node => replication-factor 1)
kubectl -n sre-lab exec deploy/kafka -- /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create --topic pedidos --partitions 3 --replication-factor 1

kubectl -n sre-lab exec deploy/kafka -- /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --describe --topic pedidos
# Topic: pedidos  PartitionCount: 3  ReplicationFactor: 1
#   Partition: 0  Leader: 0  Replicas: 0  Isr: 0
#   Partition: 1  Leader: 0  Replicas: 0  Isr: 0
#   Partition: 2  Leader: 0  Replicas: 0  Isr: 0
```

Produzindo 10 mensagens com chave (`parse.key=true`):

```bash
printf 'cliente1:pedido-1\ncliente1:pedido-4\n...cliente0:pedido-9\n' | \
  kubectl -n sre-lab exec -i deploy/kafka -- /opt/kafka/bin/kafka-console-producer.sh \
  --bootstrap-server localhost:9092 --topic pedidos \
  --property parse.key=true --property key.separator=:
```

Consumindo 5 e deixando 5 de propósito (lag):

```bash
# consome as 5 primeiras do começo do tópico
kubectl -n sre-lab exec deploy/kafka -- /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic pedidos --group lab-group \
  --from-beginning --max-messages 5 --property print.key=true

# o grupo "lab-group" mostrou:
# PARTITION 0: CURRENT-OFFSET 2 | LOG-END-OFFSET 7 | LAG 5
# PARTITION 1: 0 | 0 | 0
# PARTITION 2: 3 | 3 | 0
kubectl -n sre-lab exec deploy/kafka -- /opt/kafka/bin/kafka-consumer-groups.sh \
  --bootstrap-server localhost:9092 --describe --group lab-group
```

Consumindo o restante → `LAG` volta para `0` em todas as partições.

Observações do resultado real:
- com **3 chaves diferentes**, o hash (murmur2) jogou `cliente0`/`cliente1` na partição 0 e `cliente2` na 2; a partição 1 ficou vazia. Chave define a partição: a mesma chave sempre cai na mesma partição (por isso só uma partição acumulou lag).
- `CURRENT-OFFSET` = quantas mensagens o grupo já consumiu; `LOG-END-OFFSET` = total na partição; `LAG = LOG-END-OFFSET - CURRENT-OFFSET`. **Lag total = soma das partições.**
- `Consumer group 'lab-group' has no active members` só indica que o consumidor desconectou (console consumer saiu); os offsets ficam gravados no tópico interno `__consumer_offsets`.

### Como investigaria um lag (roteiro)
1. `kafka-consumer-groups.sh --describe --group <g>` → qual partição/cujo lag e se há consumer ativo.
2. `kafka-consumer-groups.sh --describe --members --verbose --group <g>` → distribuição de partições por consumer.
3. Consumers estão vivos? (pods, CPU, restarts, logs de erro/rebalance).
4. Mensagem "veneno" que falha sempre → reprocessa infinitamente; precisa de retry/DLQ.
5. Parâmetros: `max.poll.records`/`max.poll.interval.ms` (rebalance), número de partições vs consumidores.
6. Se o lag só cresce: consumidor lento, partições insuficientes para escalar, broker saturado ou produtor aumentou volume.

### Criar tópicos na nuvem (fora do lab)
O comando é o mesmo; mudam o bootstrap e a autenticação (`--command-config client.properties`):
- **AWS MSK** (IAM): `bootstrap.servers=<msk-bootstrap>:9096`, `security.protocol=SASL_SSL`, `sasl.mechanism=AWS_MSK_IAM` (lib `aws-msk-iam-auth`); criar cluster via console/Terraform (`aws_msk_cluster`).
- **Confluent Cloud / Redpanda / Aiven**: `SASL_SSL` + usuário/API key.
```bash
kafka-topics.sh --bootstrap-server $BOOTSTRAP --command-config client.properties \
  --create --topic pedidos --partitions 3 --replication-factor 3
```
Em produção use `replication-factor 3` (mínimo 2) e `min.insync.replicas=2`.

## RabbitMQ: fila com DLQ e mensagem rejeitada (passo a passo)

Conceito do fluxo: `producer → exchange (amq.default) → fila pedidos`; se o consumer rejeitar sem requeue (`reject_requeue_false` / `basic.nack`), a mensagem é **dead-lettered** para `pedidos.dlx → pedidos.dlq`.

```bash
# 1) Exchanges/filas (rabbitmqadmin para o basico; API HTTP para o argumento JSON)
kubectl -n sre-lab exec deploy/rabbitmq -- sh -c '
  rabbitmqadmin -u lab -p lab123 declare exchange name=pedidos.dlx type=direct
  rabbitmqadmin -u lab -p lab123 declare queue name=pedidos.dlq durable=true
  rabbitmqadmin -u lab -p lab123 declare binding source=pedidos.dlx destination=pedidos.dlq routing_key=pedidos

  curl -s -u lab:lab123 -X PUT http://localhost:15672/api/queues/%2F/pedidos \
    -H "content-type: application/json" \
    -d "{\"durable\":true,\"arguments\":{\"x-dead-letter-exchange\":\"pedidos.dlx\",\"x-dead-letter-routing-key\":\"pedidos\"}}"
'

# 2) Publicar 1 mensagem
kubectl -n sre-lab exec deploy/rabbitmq -- rabbitmqadmin -u lab -p lab123 \
  publish exchange=amq.default routing_key=pedidos payload="pedido-que-vai-falhar"
# -> pedidos: 1 mensagem

# 3) Simular consumer rejeitando (get + reject sem requeue)
kubectl -n sre-lab exec deploy/rabbitmq -- rabbitmqadmin -u lab -p lab123 \
  get queue=pedidos ackmode=reject_requeue_false count=1

# 4) Conferir: pedidos=0, pedidos.dlq=1
kubectl -n sre-lab exec deploy/rabbitmq -- rabbitmqctl list_queues name messages consumers
# pedidos.dlq  1  0
# pedidos      0  0
```

Dica: pelo **management API** o JSON de `arguments` vai no corpo da requisição, sem o problema de aspas do `rabbitmqadmin` no Windows/PowerShell.

### Management UI (port-forward)
```bash
kubectl -n sre-lab port-forward svc/rabbitmq 15672:15672
# abra http://localhost:15672  usuário lab  senha lab123
```
Abas: **Queues** (profundidade, consumers, rate), **Exchanges**, **Connections**, **Channels**, **Admin**. Para AMQP puro (fora do browser), `port-forward svc/rabbitmq 5672:5672` e `amqp://lab:lab123@localhost:5672`.

### Acessar a API de management de dentro do pod
```bash
kubectl -n sre-lab exec deploy/rabbitmq -- curl -s -u lab:lab123 http://localhost:15672/api/queues
kubectl -n sre-lab exec deploy/rabbitmq -- curl -s -u lab:lab123 http://localhost:15672/api/overview
```

## Elasticsearch: teste rápido

```bash
kubectl -n sre-lab exec deploy/elasticsearch -- curl -s "localhost:9200/_cluster/health?pretty"
# status: green, number_of_nodes: 1
kubectl -n sre-lab exec deploy/elasticsearch -- curl -s -XPUT "localhost:9200/pedidos/_doc/1?pretty" \
  -H 'Content-Type: application/json' -d '{"cliente":"cliente1","valor":99.9}'
kubectl -n sre-lab exec deploy/elasticsearch -- curl -s "localhost:9200/pedidos/_search?q=cliente1&pretty"
```
- **green**: todos os shards primários e réplicas atribuídos.
- **yellow**: primários OK, mas réplicas não alocadas (normal com **1 node** e índice com `number_of_replicas >= 1`).
- **red**: algum shard primário sem alocação → perda de dados/busca.

## Exercícios
### Kafka
- [ ] Suba o manifest e crie um topic com 3 partições.
- [ ] Produza 10 mensagens e consuma com um consumer group.
- [ ] Simule lag (consumer lento) e descreva como investigaria.

### RabbitMQ
- [ ] Suba o manifest e acesse a management UI (port-forward).
- [ ] Crie uma queue com DLQ e publique uma mensagem rejeitada.
- [ ] Explique quando usar RabbitMQ vs Kafka.

### Elasticsearch
- [ ] Suba o manifest e verifique `_cluster/health`.
- [ ] Crie um índice, insira um documento e faça uma busca.
- [ ] Explique o que significa cluster yellow.

## Comandos úteis (referência)
```bash
# Kafka (dentro do pod)
kafka-topics.sh --bootstrap-server localhost:9092 --list
kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group my-group

# RabbitMQ
rabbitmqctl list_queues name messages consumers

# Elasticsearch
curl http://localhost:9200/_cluster/health?pretty
curl http://localhost:9200/_cat/indices?v
```

## Checklist de fixação
- [ ] Sei explicar offset/lag no Kafka
- [ ] Sei explicar exchange/queue/DLQ no RabbitMQ
- [ ] Sei explicar shard/replica e health no Elasticsearch
- [ ] Sei investigar "fila crescendo" e "consumer lag"

## Respostas das perguntas do módulo (para estudar)

### Kafka
- **Topic com 3 partições**: `kafka-topics.sh --create --topic pedidos --partitions 3 --replication-factor 1` (no lab single-node). Em produção `--replication-factor 3`.
- **Produzir 10 e consumir com consumer group**: producer grava no tópico; consumer com `--group lab-group` lê e grava offsets. Cada partição é lida por **1 consumer do grupo**; consumers extras ficam ociosos além do número de partições. Isso é o que permite escalar consumo e, ao mesmo tempo, impede duas instâncias do mesmo grupo processarem a mesma mensagem.
- **Simular lag e investigar**: pare o consumer com mensagens pendentes (ou consuma só parte) e rode `kafka-consumer-groups.sh --describe --group lab-group`. `LAG = LOG-END-OFFSET - CURRENT-OFFSET`. Investigação: ver partições com lag, consumer ativo/morto, rebalance, erros no log do consumer, `max.poll.interval.ms`, poison message, falta de partições/consumers, broker saturado.
- **Offset**: ponteiro do consumer group por partição (mensagens já lidas). **Lag**: quantas ainda faltam. Offsets ficam no tópico interno `__consumer_offsets`.

### RabbitMQ
- **Management UI**: `kubectl -n sre-lab port-forward svc/rabbitmq 15672:15672`, abrir `http://localhost:15672` (`lab`/`lab123`).
- **Queue com DLQ**: declare `pedidos.dlx` (exchange) + `pedidos.dlq` (queue) + binding; declare `pedidos` com `x-dead-letter-exchange=pedidos.dlx` e `x-dead-letter-routing-key=pedidos`. Consumer com `nack/reject` e `requeue=false` (ou TTL/max-length) manda a mensagem para a DLQ, onde pode ser inspecionada/reprocessada.
- **RabbitMQ vs Kafka**: RabbitMQ é broker de fila — mensagem entregue e removida no ack, roteamento por exchange/binding, ótimo para tarefas com retry/DLQ e baixa latência por mensagem. Kafka é log particionado — mensagens retidas por retenção, consumidores independentes releem do offset, ótimo para streaming/eventos em alto volume e múltiplos leitores.
- **"Fila crescendo"**: `rabbitmqctl list_queues name messages consumers` (ou UI). Consumer caiu/lento? `messages_unacknowledged` alto? `rabbitmqctl list_consumers`, `rabbitmqctl list_channels`, conexões, CPU/memória, disco (alarm de disco bloqueia publishers), `x-max-length`/TTL, poison message indo para retry/DLQ. Ação: escalar consumers, corrigir código, configurar DLQ/retry.

### Elasticsearch
- **`_cluster/health`**: `status` green/yellow/red, `unassigned_shards`, `active_shards`.
- **Índice/documento/busca**: `PUT /pedidos/_doc/1` e `GET /pedidos/_search?q=...`.
- **Yellow**: primários alocados, réplicas não — normal em cluster de 1 nó. Não perde dado; perde redundância. Em produção: adicionar nós ou ajustar `number_of_replicas`.

### Conceitos que caem em entrevista
- **Kafka**: partição é unidade de paralelismo e ordem; chave define partição; consumer group distribui partições; releitura por offset; retenção não depende de consumo.
- **RabbitMQ**: exchange decide o destino (direct=chave exata, topic=padrão, fanout=todas, headers); binding liga exchange a queue; **prefetch/qos** limita mensagens em voo; **DLX** captura rejeitadas/expiradas; **ack manual** evita perda.
- **Elasticsearch**: shard = pedaço do índice (paralelismo), réplica = cópia (HA e leitura); mappings definem tipos; health por shards alocados.