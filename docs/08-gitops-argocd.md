# 08 — GitOps com Argo CD

## Conceitos-chave
- **GitOps**: o Git é a fonte de verdade do estado desejado. Mudanças passam por PR/review.
- **Reconciliation loop**: o Argo CD compara o estado do cluster com o Git e reconcilia (sync).
- **Drift**: diferença entre o que está no cluster e o que está no Git. Com `selfHeal`, o Argo corrige.
- **Prune**: remove do cluster recursos que foram removidos do Git.
- **Application**: CRD do Argo CD que aponta para um repo/path e um destino (cluster/namespace).

## O que este lab implementa
- `gitops/argocd-application.yaml`: Application apontando para `k8s/base/` deste repositório.

## Pré-requisitos
- Cluster Kubernetes funcionando (local: kind/minikube; remoto: EKS).
- `kubectl` apontando para o cluster (`kubectl cluster-info`).
- Para kind local: nós `Ready` (CNI instalada) e a imagem `sre-lab-app:local` carregada (`kind load docker-image ...`).

## Passo a passo (cluster local)

### 1) Instalar o Argo CD
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# aguardar os pods
kubectl -n argocd get pods -w
```

### 2) Acessar a UI do Argo CD (port-forward)
```bash
kubectl -n argocd port-forward svc/argocd-server 8443:443
# abrir: https://localhost:8443
```

Obter a senha inicial (usuário `admin`):
```bash
# Linux/macOS/WSL
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo

# PowerShell
[System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String((kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}")))
```

### 3) Aplicar a Application do lab
```bash
kubectl apply -f gitops/argocd-application.yaml
kubectl -n argocd get applications
```

Pela UI você verá a aplicação `sre-lab-app` sincronizando. Pela CLI (opcional, com `argocd` CLI):
```bash
argocd app get sre-lab-app
argocd app sync sre-lab-app
```

### 4) Validar o deploy
```bash
kubectl -n sre-lab get pods,svc
kubectl -n sre-lab port-forward svc/sre-lab-app 8080:80
curl http://localhost:8080/health
```

## Fluxo GitOps na prática
1. Edite um manifest em `k8s/base/` (ex.: `replicas` no Deployment).
2. Faça commit e `git push` para `main`.
3. O Argo CD detecta a mudança e sincroniza automaticamente (polling ~3 min por padrão; ou configure webhook).
4. Confirme no cluster: `kubectl -n sre-lab get deploy sre-lab-app`.

## Exercícios
1. **Drift + selfHeal:** altere manualmente o número de replicas (`kubectl -n sre-lab scale deploy/sre-lab-app --replicas=1`) e observe o Argo restaurar o estado do Git.
2. **Prune:** remova um recurso do `k8s/base/` (em uma branch de teste), faça sync e verifique se o recurso foi removido do cluster.
3. **Rollback GitOps:** reverta um commit no Git e observe o Argo voltar o estado anterior.
4. **Sync manual:** desative `automated` na Application e faça sync manual pela UI/CLI. Discuta prós e contras.
5. **Health:** force um pod a quebrar (imagem inválida) e veja como o Argo reporta `Degraded`.

## Troubleshooting
```bash
kubectl -n argocd get applications
kubectl -n argocd describe application sre-lab-app
kubectl -n argocd logs deploy/argocd-application-controller
kubectl -n argocd logs deploy/argocd-repo-server
```

- **Application OutOfSync**: há diferença entre Git e cluster; verifique o diff na UI.
- **repoURL inacessível**: confira a URL (repo público/privado, credenciais).
- **Permission denied**: Argo CD precisa de permissão para criar recursos no namespace destino.

## Checklist de fixação
- [x] Sei explicar GitOps e por que o Git é a fonte de verdade
- [x] Sei instalar o Argo CD e acessar a UI
- [x] Sei criar uma Application apontando para um path do repo
- [x] Sei explicar `prune` e `selfHeal`
- [x] Sei fazer rollback via Git (revert)
- [x] Sei diagnosticar uma Application `OutOfSync`/`Degraded`
