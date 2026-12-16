# SLO / Error Budget (exemplo)

## Serviço: sre-lab-app

### SLI 1 — Disponibilidade (HTTP success rate)
- **Definição:** `requisições bem-sucedidas (não-5xx) / total de requisições`
- **SLO:** 99.9% em janela de 30 dias

### Cálculo de error budget (30 dias)
- Tempo total (30d): 30 * 24 * 60 = **43.200 minutos**
- Budget 99.9%: 0.1% de 43.200 = **43,2 minutos/mês** (~43m 12s)
- Budget 99.5%: 0.5% de 43.200 = **216 minutos/mês** (3h 36m)
- Budget 99.0%: 1.0% de 43.200 = **432 minutos/mês** (7h 12m)

### Política de consumo do budget (exemplo)
- < 50% consumido: deploys normais.
- 50–75%: aumentar cautela, reforçar testes/rollback.
- 75–100%: congelar features não críticas, priorizar confiabilidade.
- 100% estourado: freeze de mudanças, plano de ação obrigatório.

### SLI 2 — Latência
- **Definição:** p95 de latência de requisições HTTP no endpoint `/`
- **SLO:** p95 < 300ms em 30 dias

### Como medir (Prometheus - exemplo)
```promql
# Disponibilidade (sucesso)
sum(rate(http_requests_total{job="sre-lab-app",status!~"5.."}[5m]))
/
sum(rate(http_requests_total{job="sre-lab-app"}[5m]))

# Latência p95
histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{job="sre-lab-app"}[5m])) by (le))
```

> Nota: a app de exemplo expõe métricas simples em `/metrics` (counter/gauge). Para histogramas de latência, integre uma lib Prometheus no app (exercício avançado).