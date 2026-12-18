# Notas de estudo — DevOps / SRE Sênior

Use este arquivo para registrar seu progresso, aprendizados e evidências durante o laboratório.
Marque os itens concluídos com `[x]` e adicione observações curtas (o que aprendi, erros encontrados, como resolvi).

## Como usar

- Siga a trilha em ordem: [Plano de estudo](docs/00-plano-de-estudo.md).
- Para cada tema, leia os conceitos, faça os exercícios e feche o checklist.
- Registre comandos e decisões no [Diário de estudo](#diário-de-estudo) e anexe os prints na [Galeria de evidências](#evidências-prints).
- Para adicionar um print: salve o arquivo em `docs/` e inclua uma entrada nova na galeria (com o número e o nome do arquivo). Depois cite o número na linha **Evidências** do tema correspondente.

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
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

### 01 — AWS + EKS + Terraform
- Guia: [docs/01-aws-eks.md](docs/01-aws-eks.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/01-aws-eks.md#exercícios)
  - [ ] Validar o [Checklist de fixação](docs/01-aws-eks.md#checklist-de-fixação)
- Evidências:
  - Print 15 (Terraform canvas) — ver [galeria de prints](#evidências-prints).

### 02 — Kubernetes / EKS
- Guia: [docs/02-kubernetes-eks.md](docs/02-kubernetes-eks.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/02-kubernetes-eks.md#exercícios)
  - [ ] Praticar os [Comandos de troubleshooting](docs/02-kubernetes-eks.md#comandos-de-troubleshooting-decore)
  - [ ] Simular os [Cenários de falha](docs/02-kubernetes-eks.md#cenários-de-falha-para-praticar)
  - [ ] Instalar o metrics-server e tirar o HPA de `<unknown>` ([HPA e metrics-server](docs/02-kubernetes-eks.md#hpa-e-metrics-server))
  - [ ] Diagnosticar e corrigir `cni plugin not initialized` no kind/minikube ([CNI: nodes NotReady](docs/02-kubernetes-eks.md#cni-nodes-notready-cni-plugin-not-initialized))
  - [x] Diagnosticar e corrigir `CreateContainerConfigError` por `USER` não numérico com `runAsNonRoot` ([Pod hardened](docs/02-kubernetes-eks.md#pod-hardened-em-createcontainerconfigerror-runasnonroot--user-não-numérico))
  - [ ] Validar o [Checklist de fixação](docs/02-kubernetes-eks.md#checklist-de-fixação)
- Evidências:
  - Prints 01–05 e 14 (kind, deploy/app, CNI e HPA) — ver [galeria de prints](#evidências-prints).

### 03 — CI/CD com Jenkins + Groovy
- Guia: [docs/03-cicd-jenkins.md](docs/03-cicd-jenkins.md)
- Tarefas:
  - [x] Instalar os plugins do pipeline: **NodeJS** (`nodejs`, obrigatório) e **Docker Pipeline** (`docker-workflow`, opcional) — ver [Plugins usados neste lab](docs/03-cicd-jenkins.md#plugins-usados-neste-lab-o-que-tive-que-incluir)
  - [ ] Fazer os [Exercícios](docs/03-cicd-jenkins.md#exercícios)
  - [ ] Revisar [Boas práticas](docs/03-cicd-jenkins.md#boas-práticas)
  - [ ] Validar o [Checklist de fixação](docs/03-cicd-jenkins.md#checklist-de-fixação)
- Evidências:
  - Prints 06–12 (Jenkins local: job, build #22, stages, plugins e Tools) — ver [galeria de prints](#evidências-prints).

### 04 — DevSecOps
- Guia: [docs/04-seguranca-devsecops.md](docs/04-seguranca-devsecops.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/04-seguranca-devsecops.md#exercícios)
  - [ ] Revisar o [Fluxo de tratamento de vulnerabilidade](docs/04-seguranca-devsecops.md#fluxo-de-tratamento-de-vulnerabilidade-operacional)
  - [ ] Validar o [Checklist de fixação](docs/04-seguranca-devsecops.md#checklist-de-fixação)
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

### 05 — Observabilidade e SRE
- Guia: [docs/05-observabilidade-sre.md](docs/05-observabilidade-sre.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/05-observabilidade-sre.md#exercícios)
  - [ ] Montar/revisar o [Runbook mínimo](docs/05-observabilidade-sre.md#runbook-mínimo-exemplo-higherrorrate)
  - [ ] Validar o [Checklist de fixação](docs/05-observabilidade-sre.md#checklist-de-fixação)
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

### 06 — Kafka, RabbitMQ e Elasticsearch
- Guia: [docs/06-mensageria-busca.md](docs/06-mensageria-busca.md)
- Tarefas:
  - [x] Corrigir `ImagePullBackOff` do Kafka (`bitnami/kafka:3.7` removida → `apache/kafka:3.7.0`) ([Kafka: ImagePullBackOff](docs/06-mensageria-busca.md#kafka-imagepullbackoff-com-bitnamikafka37))
  - [x] Criar tópico `pedidos` (3 partições), produzir 10 mensagens e medir lag com consumer group ([Kafka: passo a passo](docs/06-mensageria-busca.md#kafka-criar-tópico-produzir-consumir-e-medir-lag-passo-a-passo))
  - [x] Fila com DLQ no RabbitMQ e mensagem rejeitada ([RabbitMQ: fila com DLQ](docs/06-mensageria-busca.md#rabbitmq-fila-com-dlq-e-mensagem-rejeitada-passo-a-passo))
  - [x] Liberar egress da app para os brokers na NetworkPolicy ([Seu app está ligado a eles?](docs/06-mensageria-busca.md#seu-app-está-ligado-a-eles))
  - [ ] Fazer os [Exercícios](docs/06-mensageria-busca.md#exercícios)
  - [ ] Validar o [Checklist de fixação](docs/06-mensageria-busca.md#checklist-de-fixação)
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

### 07 — Troubleshooting e RCA
- Guia: [docs/07-troubleshooting-rca.md](docs/07-troubleshooting-rca.md)
- Tarefas:
  - [ ] Praticar os [Cenários de prática](docs/07-troubleshooting-rca.md#cenários-de-prática-simule-e-responda)
  - [ ] Preencher o [Template de RCA (blameless)](docs/07-troubleshooting-rca.md#template-de-rca-blameless)
  - [ ] Validar o [Checklist de fixação](docs/07-troubleshooting-rca.md#checklist-de-fixação)
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

### 08 — GitOps e Argo CD
- Guia: [docs/08-gitops-argocd.md](docs/08-gitops-argocd.md)
- Tarefas:
  - [ ] Fazer os [Exercícios](docs/08-gitops-argocd.md#exercícios)
  - [ ] Instalar o Argo CD e aplicar `gitops/argocd-application.yaml`
  - [ ] Testar drift/self-heal e rollback via Git
  - [ ] Validar o [Checklist de fixação](docs/08-gitops-argocd.md#checklist-de-fixação)
- Evidências:
  - Print 13 (Argo CD: `sre-lab-app` Healthy/Synced) — ver [galeria de prints](#evidências-prints).

### 09 — GitHub Actions e CI/CD moderno
- Guia: [docs/09-github-actions-e-gitops.md](docs/09-github-actions-e-gitops.md)
- Tarefas:
  - [ ] Entender a divisão CI (GitHub Actions) x CD (Argo CD)
  - [ ] Conferir os 4 tipos de scan em [`.github/workflows/ci.yml`](.github/workflows/ci.yml)
  - [ ] Entender a política de severidade e a diferença entre filtrar e falhar
  - [ ] Configurar `AWS_ROLE_ARN` (OIDC) e rodar o [`.github/workflows/terraform.yml`](.github/workflows/terraform.yml) em `plan`
  - [ ] Validar o [Checklist de fixação](docs/09-github-actions-e-gitops.md#checklist-de-fixação)
- Evidências:
  - Ver [galeria de prints](#evidências-prints).

## Evidências (prints)

Todos os prints abaixo estão versionados em `docs/` e valem como evidência do laboratório.
Ao identificar de qual tema é cada um, cite o número do print na linha **Evidências** do tema em [Tarefas por tema](#tarefas-por-tema).

<details>
<summary>Print 01 — <code>orca-paste-1797428604927-fed43e2e-28b4-4078-bc23-5422e5ce6a89.png</code></summary>

<img src="docs/orca-paste-1797428604927-fed43e2e-28b4-4078-bc23-5422e5ce6a89.png" width="600" alt="Print 01">

</details>

<details>
<summary>Print 02 — <code>orca-paste-1797428625659-2adc4613-886d-4d93-91a4-07fa452c0c09.png</code></summary>

<img src="docs/orca-paste-1797428625659-2adc4613-886d-4d93-91a4-07fa452c0c09.png" width="600" alt="Print 02">

</details>

<details>
<summary>Print 03 — <code>orca-paste-1797428645373-3751a576-cdd3-47e9-88a5-24607352d1d9.png</code></summary>

<img src="docs/orca-paste-1797428645373-3751a576-cdd3-47e9-88a5-24607352d1d9.png" width="600" alt="Print 03">

</details>

<details>
<summary>Print 04 — <code>orca-paste-1797428666683-7428f73d-75fc-4a02-9fab-155fdb915747.png</code></summary>

<img src="docs/orca-paste-1797428666683-7428f73d-75fc-4a02-9fab-155fdb915747.png" width="600" alt="Print 04">

</details>

<details>
<summary>Print 05 — <code>orca-paste-1797428759730-4bbdea25-a4f9-4aa7-9d72-7657129800e1.png</code></summary>

<img src="docs/orca-paste-1797428759730-4bbdea25-a4f9-4aa7-9d72-7657129800e1.png" width="600" alt="Print 05">

</details>

<details>
<summary>Print 06 — Jenkins: painel com o job <code>sre-lab-pipeline</code> e build #22 com sucesso — <code>orca-paste-1797578146519-628b1524-30fa-40f6-a9a3-ce0a3efed2a9.png</code></summary>

<img src="docs/orca-paste-1797578146519-628b1524-30fa-40f6-a9a3-ce0a3efed2a9.png" width="600" alt="Print 06 - Jenkins painel">

</details>

<details>
<summary>Print 07 — Jenkins: job <code>sre-lab-pipeline</code> com build #22 estável/success — <code>orca-paste-1797578170973-bf1163a5-483e-4948-8eb9-20e2f94b6980.png</code></summary>

<img src="docs/orca-paste-1797578170973-bf1163a5-483e-4948-8eb9-20e2f94b6980.png" width="600" alt="Print 07 - Jenkins job">

</details>

<details>
<summary>Print 08 — Jenkins: build #22 e os commits de correção (changes) — <code>orca-paste-1797578225344-50a41cac-fa54-4563-b74f-1b7885b69af2.png</code></summary>

<img src="docs/orca-paste-1797578225344-50a41cac-fa54-4563-b74f-1b7885b69af2.png" width="600" alt="Print 08 - Jenkins changes">

</details>

<details>
<summary>Print 09 — Jenkins: build #22 com todos os stages verdes (Checkout SCM → Post Actions) — <code>orca-paste-1797578297070-432b9820-3b26-4882-87fb-5156c22be617.png</code></summary>

<img src="docs/orca-paste-1797578297070-432b9820-3b26-4882-87fb-5156c22be617.png" width="600" alt="Print 09 - Jenkins stages">

</details>

<details>
<summary>Print 10 — Jenkins: tela Gerenciar Jenkins — <code>orca-paste-1797578425086-62686cf3-d6eb-405a-9c01-76a7edd49393.png</code></summary>

<img src="docs/orca-paste-1797578425086-62686cf3-d6eb-405a-9c01-76a7edd49393.png" width="600" alt="Print 10 - Jenkins gerenciar">

</details>

<details>
<summary>Print 11 — Jenkins: plugins Docker instalados (Docker API, Docker Commons, Docker Pipeline e Docker plugin) — <code>orca-paste-1797578468909-c65d53b4-8a64-4b0c-bce2-1b3e04180ab6.png</code></summary>

<img src="docs/orca-paste-1797578468909-c65d53b4-8a64-4b0c-bce2-1b3e04180ab6.png" width="600" alt="Print 11 - Jenkins plugins Docker">

</details>

<details>
<summary>Print 12 — Jenkins: Tools com NodeJS instalações e Docker instalação <code>dockerps</code> — <code>orca-paste-1797578681604-7a010418-7220-4c70-a886-8554ad0af6cb.png</code></summary>

<img src="docs/orca-paste-1797578681604-7a010418-7220-4c70-a886-8554ad0af6cb.png" width="600" alt="Print 12 - Jenkins tools">

</details>

<details>
<summary>Print 13 — Argo CD: aplicação <code>sre-lab-app</code> Healthy/Synced — <code>Captura de tela 2026-12-17 102547.png</code></summary>

<img src="docs/Captura%20de%20tela%202026-12-17%20102547.png" width="600" alt="Print 13 - Argo CD sre-lab-app">

</details>

<details>
<summary>Print 14 — HPA <code>sre-lab-app</code>: <code>FailedGetResourceMetric</code> (metrics-server ausente) — <code>orca-paste-1797512771761-3a785f76-5f67-4e28-862f-8fa75e24c430.png</code></summary>

<img src="docs/orca-paste-1797512771761-3a785f76-5f67-4e28-862f-8fa75e24c430.png" width="600" alt="Print 14 - HPA metrics-server">

</details>

<details>
<summary>Print 15 — Terraform: canvas de VPC, EKS, IAM e ECR — <code>terraform-canvas (1).png</code></summary>

<img src="docs/terraform-canvas%20%281%29.png" width="600" alt="Print 15 - Terraform canvas">

</details>

## Diário de estudo

### AAAA-MM-DD — Tema
- **O que estudei:**
- **O que pratiquei (comandos/arquivos):**
- **Erros/problemas encontrados:**
- **Como resolvi:**
- **Dúvidas pendentes:**
- **Próximo passo:**
