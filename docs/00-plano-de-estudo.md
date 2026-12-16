# Plano de estudo e checklist de fixação

Use este plano como trilha de 2–4 semanas. Ajuste o ritmo conforme sua experiência.

## Semana 1 — Fundamentos de plataforma (AWS + Terraform + EKS)

- [x] Revisar conceitos: VPC, subnets públicas/privadas, NAT, IGW, route tables, SG vs NACL
- [x] Entender IAM: roles, policies, IRSA (IAM Roles for Service Accounts) no EKS
- [x] Ler `terraform/` e explicar cada recurso
- [x] Executar `terraform fmt -check` e `terraform validate` (ou revisar mentalmente)
- [x] Entender componentes do EKS: control plane, managed node group, add-ons, kubeconfig
- [x] Praticar kubectl: get/describe/logs/exec/apply/delete/rollout

**Exercício prático:** desenhe (no papel) a arquitetura de rede do `terraform/` e explique o fluxo de tráfego de um usuário até um pod.

## Semana 2 — CI/CD + DevSecOps

- [ ] Entender pipeline declarativo Jenkins (stages, agent, environment, post)
- [ ] Ler `jenkins/Jenkinsfile` e identificar onde cada controle de segurança entra
- [ ] Entender Groovy no contexto de Jenkins (shared library, steps, vars)
- [ ] Diferenciar SAST, SCA, scan de imagem, DAST, secret scanning
- [ ] Praticar: simular correção de vulnerabilidade (bump de dependência + rebuild)
- [ ] Entender políticas: falhar pipeline por severidade, exceções com prazo

**Exercício prático:** adicione um stage fictício de "DAST" no Jenkinsfile e defina critério de gate.

## Semana 3 — Operação, observabilidade e SRE

- [ ] Conceitos SRE: SLI, SLO, SLA, error budget, toil, automação
- [ ] Golden signals: latência, tráfego, erros, saturação
- [ ] Ler `observability/` e explicar cada alerta
- [ ] Praticar troubleshooting com `docs/07-troubleshooting-rca.md`
- [ ] Fazer um RCA escrito de um incidente simulado

**Exercício prático:** defina um SLO para a API do lab (ex.: 99.9% de sucesso em 30d) e calcule o error budget.

## Semana 4 — Dados/mensageria + GitOps + consolidação

- [ ] Conceitos Kafka: topic, partition, consumer group, offset, lag
- [ ] Conceitos RabbitMQ: exchange, queue, binding, ack, DLQ
- [ ] Conceitos Elasticsearch: index, shard, replica, mapeamento, query básica
- [ ] Ler `gitops/argocd-application.yaml` e explicar sync policy
- [ ] Refazer do zero: deploy da app + pipeline mental + alerta + RCA

## Checklists de fixação rápida

### AWS/EKS

- [x] Sei explicar diferença entre subnet pública e privada
- [x] Sei o que é IRSA e por que usar
- [x] Sei atualizar kubeconfig do EKS (`aws eks update-kubeconfig ...`)
- [x] Sei o que é um managed node group ([https://docs.aws.amazon.com/pt_br/eks/latest/userguide/managed-node-groups.html /](https://docs.aws.amazon.com/pt_br/eks/latest/userguide/managed-node-groups.html) [https://www.eksworkshop.com/docs/fundamentals/compute/managed-node-groups/](https://www.eksworkshop.com/docs/fundamentals/compute/managed-node-groups/)) automatiza o provisionamento, a atualização e a gestão do ciclo de vida das instâncias **EC2** usadas como ***worker nodes***
- [x] **Karpenter :** provisiona nos sobre demanda, olahando para os pods pedentes
- [x] Terraform: 

      1`.terraform.lock.hcl` (no Git). Garantir que todos usem a **mesma versão dos provirdes**. 

      2. .tfstate Bloquear execuções simultâneas para não corromper o `.tfstate`

### Kubernetes

- [x] Sei depurar pod em CrashLoopBackOff
- [x] Sei fazer rollout/rollback (`kubectl rollout status/undo`)
- [x] Sei criar HPA e explicar métricas
- [x] Sei para que servem Requests/Limits, Probes, NetworkPolicy, RBAC

### CI/CD

- [ ] Sei estruturar Jenkinsfile declarativo
- [ ] Sei parametrizar pipeline e usar credenciais com segurança
- [ ] Sei promover artefato entre ambientes (dev/stage/prod)

### Segurança

- [ ] Sei diferença entre SAST, SCA e container scan
- [ ] Sei o que fazer quando uma CVE crítica aparece
- [ ] Sei bloquear segredo no repositório

### SRE/Observabilidade

- [ ] Sei definir SLI/SLO e calcular error budget
- [ ] Sei criar alerta baseado em sintoma (não só causa)
- [ ] Sei conduzir RCA blameless

## Evidências de estudo (recomendado)

Crie um caderno (ou `notes.md`) registrando:

- o que aprendi
- comandos que usei
- erros que encontrei e como resolvi
- perguntas que ainda tenho