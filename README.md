# Laboratório DevOps / SRE Sênior (AWS + EKS + CI/CD + Segurança)

Este repositório é um **laboratório prático** criado para fixar os conhecimentos exigidos na vaga de DevOps/SRE Sênior.

## Objetivo
Aprender fazendo: você vai provisionar infraestrutura, implantar aplicações em Kubernetes (EKS), criar pipelines CI/CD com Jenkins/Groovy, integrar segurança (SAST/SCA/scan de imagem), automatizar tarefas com Python e Node.js, e praticar troubleshooting, observabilidade e confiabilidade.

> **Nota:** O foco é estudo. Os exemplos usam valores fictícios (`example.com`, IDs de conta falsos). Adapte para sua conta AWS se quiser executar de verdade.

## Mapa de competências (vaga → lab)

| Requisito da vaga | Onde praticar |
|---|---|
| Sustentação/evolução de infraestrutura e serviços na AWS | `terraform/`, `docs/01-aws-eks.md` |
| Kubernetes / Amazon EKS | `k8s/`, `docs/02-kubernetes-eks.md` |
| Infraestrutura como código (Terraform) | `terraform/` |
| Pipelines CI/CD (construção, sustentação, evolução) | `jenkins/`, `docs/03-cicd-jenkins.md` |
| Jenkins e automações com Groovy | `jenkins/Jenkinsfile`, `jenkins/shared-library/` |
| Troubleshooting e RCA em ambientes cloud/distribuídos | `docs/07-troubleshooting-rca.md` |
| Segurança em pipelines e infraestrutura | `docs/04-seguranca-devsecops.md`, `k8s/security/` |
| Identificação/análise/tratamento de vulnerabilidades | `scripts/vuln_report.py`, `docs/04-seguranca-devsecops.md` |
| SAST, SCA e análise de imagens de containers | `jenkins/Jenkinsfile`, `docs/04-seguranca-devsecops.md` |
| Automação de segurança/correção de vulnerabilidades | `scripts/` |
| Kafka, RabbitMQ, Elasticsearch | `k8s/data/`, `docs/06-mensageria-busca.md` |
| Automações com Node.js e Python | `scripts/`, `app/` |
| Padrões técnicos, boas práticas, observabilidade, confiabilidade e segurança | `observability/`, `docs/05-observabilidade-sre.md` |
| GitOps e Argo CD | `gitops/`, `docs/08-gitops-argocd.md` |
| GitHub Actions + CI/CD moderno | `.github/workflows/`, `docs/09-github-actions-e-gitops.md` |
| Práticas de SRE | `docs/05-observabilidade-sre.md`, `docs/07-troubleshooting-rca.md` |

## Estrutura do repositório

```text
.
├── README.md
├── docs/                  # Guias teórico-práticos por tema
├── terraform/             # IaC: VPC + EKS + ECR + IAM (exemplo)
├── k8s/                   # Manifests Kubernetes (app, segurança, dados)
├── jenkins/               # Jenkinsfile declarativo + shared library Groovy
├── gitops/                # Argo CD Application
├── observability/         # Prometheus rules / alertas / SLO exemplo
├── scripts/               # Automações Python e Node.js
└── app/                   # Aplicação Node.js de exemplo (API + health checks)
```

## Pré-requisitos (para execução real)
- AWS CLI configurado (`aws configure`) e conta com permissões adequadas
- Terraform >= 1.6
- kubectl >= 1.29
- Helm >= 3.14
- Docker
- Node.js >= 20 e Python >= 3.11
- Jenkins (local via Docker) ou acesso a um Jenkins existente

> Para estudo **sem custo AWS**, você pode usar `kind`/`minikube` localmente e aplicar os manifests de `k8s/` (pule o Terraform/EKS).

## Trilha de estudos (ordem sugerida)

1. **Fundação AWS + IaC** — leia `docs/01-aws-eks.md` e revise `terraform/`.
2. **Kubernetes/EKS** — leia `docs/02-kubernetes-eks.md` e aplique `k8s/base/`.
3. **CI/CD com Jenkins** — leia `docs/03-cicd-jenkins.md` e execute `jenkins/Jenkinsfile`.
4. **DevSecOps** — leia `docs/04-seguranca-devsecops.md` e rode os scans.
5. **Observabilidade e SRE** — leia `docs/05-observabilidade-sre.md` e aplique `observability/`.
6. **Mensageria e busca** — leia `docs/06-mensageria-busca.md` e suba `k8s/data/`.
7. **Troubleshooting e RCA** — leia `docs/07-troubleshooting-rca.md` e faça os cenários.
8. **GitOps** — leia `docs/08-gitops-argocd.md` e aplique `gitops/argocd-application.yaml`.
9. **CI/CD moderno** — leia `docs/09-github-actions-e-gitops.md` (CI no GitHub Actions, infra no Terraform e deploy via Argo CD).

## Como usar este lab
- Cada doc em `docs/` tem: **conceitos-chave**, **passo a passo**, **exercícios** e **checklist de fixação**.
- Faça os exercícios na ordem. Marque os checklists.
- Ao terminar, tente explicar cada tópico em voz alta (técnica Feynman) e reproduzir sem consultar.

## Quick start local (sem AWS)
```bash
# 1) Subir cluster local
kind create cluster --name sre-lab

# 2) Build da app
docker build -t sre-lab-app:local ./app

# 3) Carregar imagem no kind e aplicar manifests
kind load docker-image sre-lab-app:local --name sre-lab
kubectl apply -f k8s/base/

# 4) Testar
kubectl -n sre-lab port-forward svc/sre-lab-app 8080:80
curl http://localhost:8080/health
```

## Critério de "aprendi"
Você consegue, sem colar:
- explicar a arquitetura VPC + EKS do Terraform;
- fazer deploy, escalar, debugar e fazer rollback no Kubernetes;
- montar um Jenkinsfile declarativo com stages de build/test/scan/deploy;
- explicar SAST vs SCA vs scan de imagem e onde cada um entra;
- escrever um script Python/Node para automatizar uma tarefa operacional;
- conduzir um RCA com timeline, causa raiz e ações preventivas;
- definir SLI/SLO e criar um alerta baseado em sintoma.
