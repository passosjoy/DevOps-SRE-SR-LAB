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

## Exercícios
1. **Escala:** aumente replicas para 3 e observe a distribuição dos pods.
2. **Rollout:** altere a tag da imagem para uma inexistente, veja o erro, e faça `kubectl rollout undo`.
3. **Probes:** quebre o endpoint `/health` (mentalmente) e explique o efeito de liveness vs readiness.
4. **Recursos:** remova requests/limits e discuta risco de noisy neighbor / OOMKilled.
5. **Segurança:** aplique a `NetworkPolicy` e valide quem consegue acessar o pod.
6. **RBAC:** aplique o role readonly e teste permissões com `kubectl auth can-i`.
7. **HPA:** instale o metrics-server, confirme `kubectl top pods` e veja o HPA sair de `<unknown>`. Gere carga e observe o scale-out.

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

## Cenários de falha para praticar
- **ImagePullBackOff**: imagem/tag errada, falta permissão no ECR.
- **CrashLoopBackOff**: app quebrando na inicialização, env inválida.
- **Pending**: sem recurso no cluster, node selector/affinity impossível.
- **Service sem endpoint**: selector não bate com labels do pod.

## Checklist de fixação
- [x] Sei explicar Deployment vs Pod vs ReplicaSet
- [x] Sei debugar um pod com describe/logs/events
- [x] Sei fazer rollback
- [x] Sei explicar readiness/liveness/startup
- [x] Sei explicar por que requests/limits importam
- [x] Sei aplicar NetworkPolicy e RBAC básico
- [ ] Sei explicar por que o HPA fica `<unknown>` sem metrics-server
- [ ] Sei validar a Resource Metrics API (`kubectl get apiservice`)