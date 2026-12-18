# 02 — Kubernetes / EKS

## Conceitos-chave
- **Deployment**: gerencia réplicas e rollout de Pods.
- **Service**: expõe Pods internamente (ClusterIP) ou externamente (LoadBalancer).
- **Ingress**: roteamento HTTP/HTTPS (no EKS, geralmente via AWS Load Balancer Controller).
- **ConfigMap/Secret**: configuração e segredos (Secret não é criptografia forte por padrão).
- **Requests/Limits**: reserva e teto de CPU/memória (impacta scheduling e estabilidade).
- **Probes**: liveness (reinicia), readiness (tira do tráfego), startup (apps lentas).
- **HPA**: escala horizontal por métrica.
- **NetworkPolicy**: firewall L3/L4 entre pods.
- **RBAC**: controla quem pode fazer o quê na API do Kubernetes.

## Manifests do lab
- `k8s/base/namespace.yaml`
- `k8s/base/configmap.yaml`
- `k8s/base/deployment.yaml`
- `k8s/base/service.yaml`
- `k8s/base/hpa.yaml`
- `k8s/security/networkpolicy.yaml`
- `k8s/security/rbac-readonly.yaml`
- `k8s/security/pod-security-context-example.yaml`

## Passo a passo (cluster local ou EKS)
```bash
kubectl apply -f k8s/base/namespace.yaml
kubectl apply -f k8s/base/configmap.yaml
kubectl apply -f k8s/base/deployment.yaml
kubectl apply -f k8s/base/service.yaml
kubectl apply -f k8s/base/hpa.yaml

kubectl -n sre-lab get pods -o wide
kubectl -n sre-lab describe deploy/sre-lab-app
kubectl -n sre-lab logs deploy/sre-lab-app
kubectl -n sre-lab port-forward svc/sre-lab-app 8080:80
curl http://localhost:8080/health
```

## HPA e metrics-server

O HPA em `k8s/base/hpa.yaml` usa a **Resource Metrics API** (`metrics.k8s.io`). Ela **não vem instalada no kind/minikube** (no EKS, normalmente já existe o add-on). Sem ela:

```
resource cpu on pods (as a percentage of request): <unknown> / 70%
ScalingActive  False  FailedGetResourceMetric  ... the server could not find the requested resource (get pods.metrics.k8s.io)
```

`Deployment pods: 2 current / 0 desired` é efeito colateral: sem métrica, o HPA não consegue calcular o `desiredReplicas`.

### Diagnóstico
```bash
kubectl get apiservice v1beta1.metrics.k8s.io
kubectl get --raw /apis/metrics.k8s.io/v1beta1/pods | head -c 200
kubectl -n sre-lab top pods
kubectl -n sre-lab describe hpa sre-lab-app
```

### Instalar no kind
```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# O kubelet do kind usa certificado autoassinado:
kubectl -n kube-system patch deployment metrics-server --type=json \
  -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

kubectl -n kube-system rollout status deploy/metrics-server --timeout=120s
```

Se ainda falhar, adicione também `--kubelet-preferred-address-types=InternalIP,Hostname,ExternalIP`.

### EKS
```bash
kubectl get apiservice v1beta1.metrics.k8s.io
# Se não existir, habilite o add-on (o EKS costuma já trazer):
aws eks update-addon --cluster-name sre-lab-dev-eks --addon-name metrics-server --resolve-conflicts OVERWRITE
```

### Validação
```bash
kubectl get apiservice v1beta1.metrics.k8s.io   # AVAILABLE=True
kubectl top nodes
kubectl -n sre-lab top pods                     # mostra CPU/memória em vez de erro
kubectl -n sre-lab get hpa -w                   # "current" deixa de ser <unknown>
```

### Pré-requisitos para o HPA escalar
- [ ] APIService de métricas `AVAILABLE=True`
- [ ] Pods com `resources.requests` (lab: cpu `100m`, memory `128Mi`)
- [ ] Pods `Running`/`Ready` (pod não pronto não gera métrica utilizável)
- [ ] Nodes `Ready` — em kind, CNI instalada; node `NotReady` também quebra métricas

## CNI: nodes `NotReady` (`cni plugin not initialized`)

Sem CNI, o kubelet reporta:

```
KubeletNotReady  container runtime network not ready: NetworkReady=false reason:NetworkPluginNotReady message:docker: network plugin is not ready: cni config uninitialized
```

Os nós ficam `NotReady` com o taint `node.kubernetes.io/not-ready:NoSchedule`. Consequência direta: **nenhum pod é agendado** (fica `Pending`) e o HPA continua `<unknown>` — é a mesma causa raiz da seção anterior.

### Diagnóstico
```bash
kubectl get nodes -o wide
kubectl describe node <node> | Select-String -Pattern "Ready|Taints|cni"
kubectl get pods -A -o wide | grep -Ei "calico|flannel|cilium|kindnet|weave"
kubectl get events -A --field-selector reason=NetworkNotReady
```

### kind

Por padrão o kind já instala o **kindnetd**. Se o cluster foi criado com `disableDefaultCNI: true` no config, instale outro CNI:

```bash
# CIDR padrão do kind é 10.244.0.0/16 (confira antes):
kubectl get nodes -o jsonpath='{.items[0].spec.podCIDR}'

kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml

# Alternativa (Calico):
# kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.28.0/manifests/calico.yaml

kubectl -n kube-system rollout status ds/kube-flannel-ds --timeout=180s
kubectl get nodes -o wide    # STATUS deve virar Ready
```

Se o cluster foi criado sem CNI de propósito, a forma mais limpa é recriá-lo sem `disableDefaultCNI: true`:

```bash
kind delete cluster --name cka
kind create cluster --name cka --config kind-config.yaml
```

> Depois de corrigir o CNI, recarregue a imagem local se necessário:
> `kind load docker-image sre-lab-app:local --name cka`

### minikube

O minikube escolhe um CNI conforme o driver; você pode forçar na criação:

```bash
minikube delete
minikube start --cni=flannel     # ou --cni=calico / --cni=cilium
```

Em cluster já existente, use o add-on (evite dois CNIs ao mesmo tempo):

```bash
minikube addons list | grep -Ei "calico|flannel|cilium|kindnet"
minikube addons enable flannel
kubectl get nodes -o wide
```

### EKS

O EKS usa o **AWS VPC CNI** (DaemonSet `aws-node` em `kube-system`):

```bash
kubectl -n kube-system get ds aws-node
kubectl -n kube-system rollout status ds/aws-node --timeout=180s
```

Se o DaemonSet não existir, habilite o add-on `vpc-cni` (via `aws eks update-addon` ou Console).

### Validação final
```bash
kubectl get nodes                           # STATUS Ready e sem taint not-ready
kubectl -n sre-lab get pods -o wide         # pods agendados e Running
kubectl -n sre-lab top pods                 # métricas (depende do metrics-server)
kubectl -n sre-lab get hpa
```

## Exercícios
1. **Escala:** aumente replicas para 3 e observe a distribuição dos pods.
2. **Rollout:** altere a tag da imagem para uma inexistente, veja o erro, e faça `kubectl rollout undo`.
3. **Probes:** quebre o endpoint `/health` (mentalmente) e explique o efeito de liveness vs readiness.
4. **Recursos:** remova requests/limits e discuta risco de noisy neighbor / OOMKilled.
5. **Segurança:** aplique a `NetworkPolicy` e valide quem consegue acessar o pod.
6. **RBAC:** aplique o role readonly e teste permissões com `kubectl auth can-i`.
7. **HPA:** instale o metrics-server, confirme `kubectl top pods` e veja o HPA sair de `<unknown>`. Gere carga e observe o scale-out.
8. **CNI:** com o cluster `NotReady`, rode o diagnose, instale o CNI e veja os pods saírem de `Pending`.

## Comandos de troubleshooting (decore)
```bash
kubectl -n sre-lab get events --sort-by=.lastTimestamp
kubectl -n sre-lab describe pod <pod>
kubectl -n sre-lab logs <pod> --previous
kubectl -n sre-lab exec -it <pod> -- sh
kubectl -n sre-lab top pods
kubectl -n sre-lab rollout status deploy/sre-lab-app
kubectl -n sre-lab rollout undo deploy/sre-lab-app
```

## Pod hardened em `CreateContainerConfigError` (`runAsNonRoot` + `USER` não numérico)

Sintoma no `describe pod`:

```
State: Waiting
  Reason: CreateContainerConfigError
Warning Failed ... Error: container has runAsNonRoot and image has non-numeric user (app), cannot verify user is non-root
```

Causa: com `securityContext.runAsNonRoot: true`, o kubelet precisa saber que o UID do container não é 0. Se a imagem tem `USER app` (nome, sem UID), ele não consegue verificar e bloqueia a criação do container — mesmo que o usuário no `/etc/passwd` seja não-root.

Correção (aplicada em `app/Dockerfile`, `k8s/base/deployment.yaml` e `k8s/security/pod-security-context-example.yaml`):

```dockerfile
# imagem: UID/GID numéricos explícitos
RUN addgroup -g 10001 -S app && adduser -u 10001 -S app -G app
USER 10001:10001
```

```yaml
# Pod/Deployment: securityContext numérico alinhado à imagem
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  runAsGroup: 10001
  fsGroup: 10001
```

```bash
docker build -t sre-lab-app:local ./app
kind load docker-image sre-lab-app:local --name cka
kubectl -n sre-lab apply -f k8s/security/pod-security-context-example.yaml
kubectl -n sre-lab get pod hardened-example
```

> Obs.: o Pod `hardened-example` é um Pod "solto" — `securityContext` não é patchável via `kubectl apply`; é preciso `kubectl delete pod` e recriar. Se o `runAsUser` estiver só no Pod e divergente da imagem, alinhe os dois (ou use um UID numérico na imagem).

## Cenários de falha para praticar
- **ImagePullBackOff**: imagem/tag errada, falta permissão no ECR.
- **CreateContainerConfigError**: `runAsNonRoot: true` com imagem de `USER` não numérico, Secret/ConfigMap ausente, volume não montado.
- **CrashLoopBackOff**: app quebrando na inicialização, env inválida.
- **Pending**: sem recurso no cluster, node selector/affinity impossível.
- **Nodes `NotReady` / pods `Pending` em massa**: CNI ausente (`cni plugin not initialized`) e taint `not-ready:NoSchedule`.
- **Service sem endpoint**: selector não bate com labels do pod.

## Checklist de fixação
- [ ] Sei explicar Deployment vs Pod vs ReplicaSet
- [ ] Sei debugar um pod com describe/logs/events
- [ ] Sei fazer rollback
- [ ] Sei explicar readiness/liveness/startup
- [ ] Sei explicar por que requests/limits importam
- [ ] Sei aplicar NetworkPolicy e RBAC básico
- [ ] Sei explicar por que o HPA fica `<unknown>` sem metrics-server
- [ ] Sei validar a Resource Metrics API (`kubectl get apiservice`)
- [ ] Sei diagnosticar `cni plugin not initialized` e instalar o CNI no kind/minikube
- [ ] Sei explicar por que node `NotReady` impede pods e métricas
- [ ] Sei diagnosticar `CreateContainerConfigError` por `USER` não numérico com `runAsNonRoot`