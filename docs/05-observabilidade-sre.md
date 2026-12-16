# 05 — Observabilidade e SRE

## Conceitos-chave
- **Observabilidade**: métricas, logs e traces para entender o sistema por fora.
- **Golden signals**: latência, tráfego, erros, saturação.
- **SLI**: indicador medido (ex.: % de requisições HTTP < 500).
- **SLO**: objetivo (ex.: 99.9% em 30 dias).
- **SLA**: acordo contratual (com consequência).
- **Error budget**: 100% - SLO. Ex.: SLO 99.9% => 0.1% de falhas permitido (~43m49s/mês).
- **Toil**: trabalho manual repetitivo sem valor duradouro; automatize.

## O que este lab traz
- `observability/prometheus-rules.yaml`: regras de alerta (sintoma).
- `observability/slo.md`: exemplo de SLI/SLO e cálculo de error budget.
- App expõe `/health`, `/ready`, `/metrics` (formato Prometheus simples).

## SLIs/SLOs sugeridos para a API
| SLI | SLO | Janela |
|---|---|---|
| Disponibilidade (reqs não-5xx / total) | 99.9% | 30 dias |
| Latência p95 do endpoint `/` | < 300ms | 30 dias |
| Taxa de sucesso de deploy | 99% | 30 dias |

## Alertas: sintoma vs causa
- **Sintoma (prefira para pager):** "taxa de erro 5xx > 2% por 5m" (usuário sofrendo).
- **Causa (geralmente ticket):** "CPU alta", "pod reiniciando". Útil, mas nem sempre afeta usuário.

## Exercícios
1. Calcule o error budget mensal para SLO 99.9% e 99.5%.
2. Escreva um SLI para o endpoint `/health`.
3. Analise `observability/prometheus-rules.yaml`: quais alertas são sintoma? quais são causa?
4. Defina runbook: o que o plantonista deve fazer quando "HighErrorRate" disparar?
5. Proponha 3 automações para reduzir toil no time.

## Runbook mínimo (exemplo: HighErrorRate)
1. Confirmar alerta (não é falso positivo / janela curta).
2. Verificar impacto: erros 5xx, latência, regiões/rotas afetadas.
3. Checar mudanças recentes: deploy, config, infra, dependência.
4. Olhar logs/metrics/traces do serviço e dependências (DB, Kafka, DNS).
5. Mitigar (rollback, scale, feature flag, circuit breaker).
6. Comunicar status.
7. Registrar timeline e abrir RCA.

## Checklist de fixação
- [ ] Sei definir SLI, SLO, SLA e error budget
- [ ] Sei escolher alertas baseados em sintoma
- [ ] Sei montar um runbook simples
- [ ] Sei usar golden signals para investigar incidente
- [ ] Sei explicar o que é toil e como reduzir