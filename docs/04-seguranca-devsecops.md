# 04 — DevSecOps (pipelines, containers, Kubernetes, cloud)

## Conceitos-chave
- **SAST** (Static Application Security Testing): analisa código-fonte (ex.: Semgrep).
- **SCA** (Software Composition Analysis): analisa dependências/bibliotecas (ex.: npm audit, Trivy fs, OWASP Dependency-Check).
- **Container Image Scan**: analisa pacotes/CVEs na imagem (ex.: Trivy, Grype).
- **Secret Scanning**: detecta segredos vazados (ex.: Gitleaks).
- **SBOM**: inventário de componentes da aplicação/imagem.

## Onde cada controle entra
| Controle | Quando | Exemplo | Gate |
|---|---|---|---|
| Secret scan | pré-commit/CI | Gitleaks | falha em qualquer achado confirmado |
| SAST | CI (build/test) | Semgrep | falha em HIGH/CRITICAL |
| SCA | CI (build/test) | npm audit / Trivy fs | falha em HIGH/CRITICAL com fix disponível |
| Image scan | após build da imagem | Trivy image | falha em CRITICAL (ou política definida) |
| IaC scan | CI (terraform) | tfsec/checkov | falha em HIGH/CRITICAL |
| DAST | staging | OWASP ZAP | falha conforme política |

## Fluxo de tratamento de vulnerabilidade (operacional)
1. **Detectar** (pipeline, scanner agendado, advisory).
2. **Triar**: é explorável no nosso contexto? há fix?
3. **Priorizar**: severidade + exposição + exploitabilidade + criticidade do ativo.
4. **Corrigir**: bump de versão, patch, hardening, mitigação compensatória.
5. **Validar**: rebuild, rescan, teste de regressão.
6. **Registrar**: ticket, evidência, prazo, exceção (se houver).
7. **Prevenir**: regra/política para não repetir.

## Exemplos práticos (comandos)
```bash
# SAST (exemplo)
semgrep --config auto ./app

# SCA / dependências
cd app && npm audit --audit-level=high

# Scan de filesystem/IaC
trivy fs --severity HIGH,CRITICAL .

# Scan de imagem
trivy image --severity HIGH,CRITICAL sre-lab-app:local

# Secrets
gitleaks detect --source .
```

## Hardening aplicado no lab
- Container roda como usuário não-root (`app/Dockerfile`, `k8s/base/deployment.yaml`)
- `securityContext` com `allowPrivilegeEscalation: false` e drop de capabilities
- Requests/limits definidos
- NetworkPolicy de exemplo em `k8s/security/`
- RBAC de leitura em `k8s/security/`

## Caso real do lab: 22 CVEs HIGH no `node-tar` do npm

A imagem base `node:26.15.0-alpine` traz o npm com um `node_modules/tar` antigo. O Trivy reportava 22 achados HIGH em `/usr/local/lib/node_modules/npm/node_modules/tar/package.json`, bloqueando o job `build_and_scan_image` (`exit-code: 1`).

**Correção aplicada:** `app/Dockerfile` virou multi-stage e a stage `runtime` remove npm/npx:

```dockerfile
USER root
RUN rm -rf /usr/local/lib/node_modules/npm \
    && rm -f /usr/local/bin/npm /usr/local/bin/npx
USER app
```

A app não tem dependências externas e não usa npm em runtime — só o binário `node`. Isso elimina o `node-tar` da imagem final sem mascarar o achado com `.trivyignore`.

**Validação:**
```bash
docker build -t sre-lab-app:local ./app
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest \
  image --severity HIGH,CRITICAL --no-progress sre-lab-app:local
# alpine: 0  |  app/package.json (node-pkg): 0
```

> Alternativas ruins: `.trivyignore` ou `ignore-unfixed: true` só para "esconder" os achados. Prefira remover o componente afetado ou atualizar a imagem base.

## Exercícios
1. Rode (ou simule) `npm audit` no `app/` e classifique um achado.
2. Defina uma política: quais severidades bloqueiam PR? e release?
3. Crie um processo de exceção: quem aprova, prazo máximo, compensação.
4. Explique por que "imagem sem CVE" não significa "sistema seguro".
5. Use `scripts/vuln_report.py` para gerar um relatório consolidado de exemplo.

## Checklist de fixação
- [ ] Sei diferenciar SAST, SCA, image scan, DAST, secret scan
- [ ] Sei priorizar vulnerabilidade por contexto (não só CVSS)
- [ ] Sei onde encaixar cada controle no CI/CD
- [ ] Sei propor remediação e validar correção
- [ ] Sei hardening básico de container/Kubernetes