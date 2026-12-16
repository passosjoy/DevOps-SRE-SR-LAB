# 07 — Troubleshooting e RCA (cloud / distribuído)

## Mentalidade

- **Estabilize primeiro**, investigue depois (mitigação antes de perfeição).
- Trabalhe por hipótese: sintoma -&gt; hipóteses -&gt; evidências -&gt; conclusão.
- Use o modelo: **o que mudou? onde dói? desde quando? qual blast radius?**

## Fluxo de troubleshooting (rápido)

1. Confirmar sintoma e impacto (métricas, alertas, usuários).
2. Delimitar escopo: serviço, versão, região, AZ, dependência.
3. Verificar mudanças recentes (deploy, config, Terraform, DNS, cert, tráfego).
4. Coletar evidências: métricas, logs, traces, eventos K8s, status AWS.
5. Mitigar: rollback, scale, restart controlado, feature flag, failover.
6. Validar recuperação.
7. Fazer RCA blameless.

## Comandos essenciais

### Kubernetes

```bash
kubectl get pods -A | grep -v Running
kubectl -n sre-lab describe pod <pod>
kubectl -n sre-lab logs <pod> --previous --tail=200
kubectl -n sre-lab get events --sort-by=.lastTimestamp
kubectl -n sre-lab top pod
kubectl -n sre-lab rollout history deploy/sre-lab-app
kubectl -n sre-lab rollout undo deploy/sre-lab-app
```

### AWS (exemplos)

```bash
aws eks describe-cluster --name sre-lab-eks --region us-east-1
aws ec2 describe-instance-status --instance-ids <id>
aws logs filter-log-events --log-group-name /aws/eks/sre-lab/cluster ...
aws elbv2 describe-target-health --target-group-arn <arn>
```

### Rede/HTTP

```bash
curl -v http://localhost:8080/health
nslookup meu-servico.svc.cluster.local
```

## Cenários de prática (simule e responda)

### Cenário A — CrashLoopBackOff após deploy

- Sintoma: pods reiniciando, erro 5xx sobe.
- Evidências: `describe` mostra exit code 1; logs mostram env faltando.
- Ações: rollback, corrigir ConfigMap/Secret, adicionar validação no pipeline.
- RCA: por que a env faltante chegou em produção? (falta de validação, falta de teste).

![](orca-paste-1797431393520-0e39b185-efb7-4bf9-b439-fe43c53da8af.png)

![](orca-paste-1797431467800-3f594aaf-f8c3-4fcc-aa2f-6a603268aef1.png)

![](orca-paste-1797431780204-814d7cbb-e20d-4eca-80fd-973957e8c7f1.png)

### Cenário B — Latência alta e timeouts

- Sintoma: p95 subiu, sem aumento de erros 500 inicialmente.
- Hipóteses: dependência lenta, saturação CPU, GC, rede, throttling.
- Evidências: métricas de latência por dependência, CPU/mem, conexões.
- Mitigação: escalar, aumentar timeout com cuidado, circuit breaker, rollback.

![](orca-paste-1797432286747-85029ebb-395e-49bf-920b-8c9c71cd6f69.png)

### Cenário C — Nós EKS NotReady

- Sintoma: pods Pending/evicted.
- Hipóteses: disco cheio, CNI, rede, instância com problema.
- Evidências: `kubectl describe node`, eventos, status EC2, logs do kubelet (via SSM).

Este erro esta no começo quando tive problema com a CNI

## Template de RCA (blameless) 

Aqui eu vou deixar isso como um template, bom para ser preenchido em qualquer cenário

```md
# RCA - <título curto>
- Data/hora (início-fim):
- Impacto (usuários, SLO, duração):
- Severidade:
- Detecção (alerta, usuário, suporte):

## Timeline
- HH:MM - evento

## Causa raiz
- (causa sistêmica, não "culpa de pessoa")

## Fatores contribuintes
- ...

## O que funcionou bem
- ...

## O que pode melhorar
- ...

## Ações corretivas
| Ação | Tipo (mitigar/prevenir) | Dono | Prazo | Status |
|---|---|---|---|---|
```

## Checklist de fixação

- [x] Sei conduzir triagem por sintoma/impacto/escopo
- [x] Sei coletar evidências em K8s e AWS
- [x] Sei fazer rollback seguro
- [x] Sei escrever RCA blameless com ações preventivas
- [x] Sei diferenciar mitigação de correção definitiva