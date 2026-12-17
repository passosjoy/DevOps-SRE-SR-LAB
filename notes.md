# Notas de estudo — DevOps / SRE Sênior

Use este arquivo para registrar seu progresso, aprendizados e evidências durante o laboratório.
Marque os itens concluídos com `[x]` e adicione observações curtas (o que aprendi, erros encontrados, como resolvi).

## Como usar

- Siga a trilha em ordem: [Plano de estudo](docs/00-plano-de-estudo.md).
- Para cada tema, leia os conceitos, faça os exercícios e feche o checklist.
- Registre evidências (comandos, prints, decisões, RCA) na seção [Diário de estudo](#diário-de-estudo).

## Progresso geral

| Tema | Guia | Exercícios | Checklist | Status |
|---|---|---|---|---|
| Plano de estudo | [00 — Plano de estudo](docs/00-plano-de-estudo.md) | — | [Checklists de fixação rápida](docs/00-plano-de-estudo.md#checklists-de-fixação-rápida) | [ ] |
| AWS + EKS + Terraform | [01 — AWS/EKS/Terraform](docs/01-aws-eks.md) | [Exercícios](docs/01-aws-eks.md#exercícios) | [Checklist de fixação](docs/01-aws-eks.md#checklist-de-fixação) | [ ] |
| Kubernetes / EKS | [02 — Kubernetes/EKS](docs/02-kubernetes-eks.md) | [Exercícios](docs/02-kubernetes-eks.md#exercícios) | [Checklist de fixação](docs/02-kubernetes-eks.md#checklist-de-fixação) | [ ] |
| CI/CD com Jenkins + Groovy | [03 — CI/CD Jenkins](docs/03-cicd-jenkins.md) | [Exercícios](docs/03-cicd-jenkins.md#exercícios) | [Checklist de fixação](docs/03-cicd-jenkins.md#checklist-de-fixação) | [ ] |
| DevSecOps | [04 — Segurança/DevSecOps](docs/04-seguranca-devsecops.md) | [Exercícios](docs/04-seguranca-devsecops.md#exercícios) | [Checklist de fixação](docs/04-seguranca-devsecops.md#checklist-de-fixação) | [ ] |
| Observabilidade e SRE | [05 — Observabilidade/SRE](docs/05-observabilidade-sre.md) | [Exercícios](docs/05-observabilidade-sre.md#exercícios) | [Checklist de fixação](docs/05-observabilidade-sre.md#checklist-de-fixação) | [ ] |
| Kafka, RabbitMQ e Elasticsearch | [06 — Mensageria e busca](docs/06-mensageria-busca.md) | [Exercícios](docs/06-mensageria-busca.md#exercícios) | [Checklist de fixação](docs/06-mensageria-busca.md#checklist-de-fixação) | [ ] |
| Troubleshooting e RCA | [07 — Troubleshooting/RCA](docs/07-troubleshooting-rca.md) | [Cenários de prática](docs/07-troubleshooting-rca.md#cenários-de-prática-simule-e-responda) | [Checklist de fixação](docs/07-troubleshooting-rca.md#checklist-de-fixação) | [ ] |
| GitOps e Argo CD | [08 — GitOps/Argo CD](docs/08-gitops-argocd.md) | [Exercícios](docs/08-gitops-argocd.md#exercícios) | [Checklist de fixação](docs/08-gitops-argocd.md#checklist-de-fixação) | [ ] |
| GitHub Actions + CI/CD moderno | [09 — GitHub Actions e GitOps](docs/09-github-actions-e-gitops.md) | [Exercícios](docs/09-github-actions-e-gitops.md#exercícios) | [Checklist de fixação](docs/09-github-actions-e-gitops.md#checklist-de-fixação) | [ ] |

## Tarefas por tema

### 00 — Plano de estudo
- Guia: [docs/00-plano-de-estudo.md](docs/00-plano-de-estudo.md)
- Tarefas:
  - [ ] Concluir [Semana 1 — Fundamentos de plataforma (AWS + Terraform + EKS)](docs/00-plano-de-estudo.md#semana-1--fundamentos-de-plataforma-aws--terraform--eks)
  - [ ] Concluir [Semana 2 — CI/CD + DevSecOps](docs/00-plano-de-estudo.md#semana-2--cicd--devsecops)
  - [ ] Concluir [Semana 3 — Operação, observabilidade e SRE](docs/00-plano-de-estudo.md#semana-3--operação-observabilidade-e-sre)
  - [ ] Concluir [Semana 4 — Dados/mensageria + GitOps + consolidação](docs/00-plano-de-estudo.md#semana-4--dadosmensageria--gitops--consolidação)
  - [ ] Revisar [Checklists de fixação rápida](docs/00-plano-de-estudo.md#checklists-de-fixação-rápida)
  - [ ] Manter [Evidências de estudo](docs/00-plano-de-estudo.md#evidências-de-estudo-recomendado)

### 01 — AWS + EKS + Terraform
- Guia: [docs/01-aws-eks.md](docs/01-aws-eks.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/01-aws-eks.md#exercícios)
  - [ ] Validar o [Checklist de fixação](docs/01-aws-eks.md#checklist-de-fixação)
- Evidências:
  - 

### 02 — Kubernetes / EKS
- Guia: [docs/02-kubernetes-eks.md](docs/02-kubernetes-eks.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/02-kubernetes-eks.md#exercícios)
  - [ ] Praticar os [Comandos de troubleshooting](docs/02-kubernetes-eks.md#comandos-de-troubleshooting-decore)
  - [ ] Simular os [Cenários de falha](docs/02-kubernetes-eks.md#cenários-de-falha-para-praticar)
  - [ ] Instalar o metrics-server e tirar o HPA de `<unknown>` ([HPA e metrics-server](docs/02-kubernetes-eks.md#hpa-e-metrics-server))
  - [ ] Diagnosticar e corrigir `cni plugin not initialized` no kind/minikube ([CNI: nodes NotReady](docs/02-kubernetes-eks.md#cni-nodes-notready-cni-plugin-not-initialized))
  - [ ] Validar o [Checklist de fixação](docs/02-kubernetes-eks.md#checklist-de-fixação)
- Evidências:
  - 

### 03 — CI/CD com Jenkins + Groovy
- Guia: [docs/03-cicd-jenkins.md](docs/03-cicd-jenkins.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/03-cicd-jenkins.md#exercícios)
  - [ ] Revisar [Boas práticas](docs/03-cicd-jenkins.md#boas-práticas)
  - [ ] Validar o [Checklist de fixação](docs/03-cicd-jenkins.md#checklist-de-fixação)
- Evidências:
  - 

### 04 — DevSecOps
- Guia: [docs/04-seguranca-devsecops.md](docs/04-seguranca-devsecops.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/04-seguranca-devsecops.md#exercícios)
  - [ ] Revisar o [Fluxo de tratamento de vulnerabilidade](docs/04-seguranca-devsecops.md#fluxo-de-tratamento-de-vulnerabilidade-operacional)
  - [ ] Validar o [Checklist de fixação](docs/04-seguranca-devsecops.md#checklist-de-fixação)
- Evidências:
  - 

### 05 — Observabilidade e SRE
- Guia: [docs/05-observabilidade-sre.md](docs/05-observabilidade-sre.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/05-observabilidade-sre.md#exercícios)
  - [ ] Montar/revisar o [Runbook mínimo](docs/05-observabilidade-sre.md#runbook-mínimo-exemplo-higherrorrate)
  - [ ] Validar o [Checklist de fixação](docs/05-observabilidade-sre.md#checklist-de-fixação)
- Evidências:
  - 

### 06 — Kafka, RabbitMQ e Elasticsearch
- Guia: [docs/06-mensageria-busca.md](docs/06-mensageria-busca.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/06-mensageria-busca.md#exercícios)
  - [ ] Validar o [Checklist de fixação](docs/06-mensageria-busca.md#checklist-de-fixação)
- Evidências:
  - 

### 07 — Troubleshooting e RCA
- Guia: [docs/07-troubleshooting-rca.md](docs/07-troubleshooting-rca.md)
- Tarefas:
  - [ ] Praticar os [Cenários de prática](docs/07-troubleshooting-rca.md#cenários-de-prática-simule-e-responda)
  - [ ] Preencher o [Template de RCA (blameless)](docs/07-troubleshooting-rca.md#template-de-rca-blameless)
  - [ ] Validar o [Checklist de fixação](docs/07-troubleshooting-rca.md#checklist-de-fixação)
- Evidências:
  - 

### 08 — GitOps e Argo CD
- Guia: [docs/08-gitops-argocd.md](docs/08-gitops-argocd.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/08-gitops-argocd.md#exercícios)
  - [ ] Instalar o Argo CD e aplicar `gitops/argocd-application.yaml`
  - [ ] Testar drift/self-heal e rollback via Git
  - [ ] Validar o [Checklist de fixação](docs/08-gitops-argocd.md#checklist-de-fixação)
- Evidências:
  - 

### 09 — GitHub Actions e CI/CD moderno
- Guia: [docs/09-github-actions-e-gitops.md](docs/09-github-actions-e-gitops.md)
- Tarefas:
  - [ ] Entender a divisão CI (GitHub Actions) x CD (Argo CD)
  - [ ] Conferir os 4 tipos de scan em [`.github/workflows/ci.yml`](.github/workflows/ci.yml)
  - [ ] Entender a política de severidade e a diferença entre filtrar e falhar
  - [ ] Configurar `AWS_ROLE_ARN` (OIDC) e rodar o [`.github/workflows/terraform.yml`](.github/workflows/terraform.yml) em `plan`
  - [ ] Validar o [Checklist de fixação](docs/09-github-actions-e-gitops.md#checklist-de-fixação)
- Evidências:
  -

## Diário de estudo

### AAAA-MM-DD — Tema
- **O que estudei:**
- **O que pratiquei (comandos/arquivos):**
- **Erros/problemas encontrados:**
- **Como resolvi:**
- **Dúvidas pendentes:**
- **Próximo passo:**
