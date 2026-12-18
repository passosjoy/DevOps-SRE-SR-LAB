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