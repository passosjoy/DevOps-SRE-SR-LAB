# 09 — GitHub Actions, Jenkins e Argo CD (quem faz o quê)

## A dúvida: "o Jenkins não faz tudo que o GitHub + Argo CD faz?"

**Faz, tecnicamente.** Um Jenkinsfile consegue rodar testes, scans, build, push de imagem e até `kubectl apply`. O ponto não é *capacidade*, é **modelo de entrega e responsabilidade**.

| Ferramenta | Natureza | Modelo | O que faz bem | O que não faz |
|---|---|---|---|---|
| Jenkins (Groovy) | Orquestrador de jobs (CI + CD) | **Push**: o pipeline acessa o cluster e aplica | Agendar jobs, integrar sistemas legados, lógica imperativa | Não é fonte de verdade do cluster; drift é invisível para ele |
| GitHub Actions | Orquestrador de jobs (CI) | **Push** (pode fazer CD, mas evite) | Build/test/scan/push com runners gerenciados | Não é controlador de reconciliação; não "vigia" o cluster |
| Argo CD | Controlador GitOps (CD) | **Pull**: roda dentro do cluster e reconcilia com o Git | Deploy declarativo, drift/self-heal, prune, rollback via Git | Não compila, não testa, não roda SAST/SCA |

Resumo: **CI constrói e verifica; CD entrega e reconcilia.** O `kubectl apply` no fim do pipeline é CD por push — funciona, mas você troca o Git como fonte de verdade por "o que o último build fez".

## Fluxo recomendado neste lab

```
dev -> PR -> GitHub Actions (teste, SAST, SCA, secrets, Trivy fs/image)
              |
              v
        merge na main -> build + publish da imagem (ECR)
              |
              v
        atualizar image tag em k8s/base (commit no Git)
              |
              v
        Argo CD detecta o commit -> sync -> cluster (sre-lab)
              |
              v
        drift manual? self-heal corrige. rollback? git revert.
```

E a infra (VPC/EKS/ECR) é tratada separadamente: `.github/workflows/terraform.yml` (validate/plan; apply manual com aprovação).

> O `jenkins/Jenkinsfile` fica no repo porque a vaga pede Jenkins/Groovy. Use-o como **referência de CI legado/orquestração**; o caminho moderno do lab é GitHub Actions + Argo CD.

### Rodando o Jenkinsfile no lab (sem AWS)

O agente Jenkins padrão não traz Node.js. O stage `Install & Test (Node.js)` detecta `node`/`npm`; se não existirem, instala Node 20 via NodeSource (requer `sudo` ou root no container do agente). O parâmetro `NODE_VERSION` controla a versão.

Para **não publicar nem fazer deploy** enquanto você não tem AWS, os parâmetros vêm com `false` por padrão:

| Parâmetro | Default | Efeito |
|---|---|---|
| `ENABLE_PUBLISH` | `false` | Controla o stage `Push (ECR)`; com `false`, nada é enviado a registry |
| `RUN_DEPLOY` | `false` | Controla `Deploy (Kubernetes/EKS)` — só roda se `ENABLE_PUBLISH` **e** `RUN_DEPLOY` forem `true` |
| `FAIL_ON_HIGH` | `true` | Falha em HIGH/CRITICAL (Semgrep/npm audit/Trivy) |
| `NODE_VERSION` | `20` | Versão instalada via NodeSource quando o agente não tem Node |

Ou seja: **build + scan rodam sempre; push e deploy são opt-in.** Isso evita "CD acidental" quando você ainda não configurou ECR/OIDC/kubeconfig.

## Política de severidade (por que "rodar tudo" não é o melhor)

`--severity` **filtra o relatório**; quem decide se o job falha é `--exit-code`, `--error` ou `--audit-level`.

| Ferramenta | Filtro | O que falha o job | Política adotada |
|---|---|---|---|
| Semgrep | `--severity ERROR` | `--error` | Bloqueia ERROR; WARNING pode virar relatório |
| npm audit | `--audit-level=high` | o próprio nível configurado | Bloqueia high/critical (`--omit=dev` reduz ruído) |
| Trivy (fs e image) | `severity: HIGH,CRITICAL` | `exit-code: '1'` | Bloqueia HIGH/CRITICAL; `ignore-unfixed: false` |
| Gitleaks | (sem nível de severidade) | qualquer achado | Bloqueia; use `--redact`/job sem comentários em PR |

Para "considerar todas as severidades", use `severity: LOW,MEDIUM,HIGH,CRITICAL` (ou omita o filtro). **Não recomendo bloquear LOW/MEDIUM**: o pipeline passa a falhar por achados de baixo risco e perde utilidade. Melhor: bloquear HIGH/CRITICAL e publicar MEDIUM/LOW como relatório/SARIF.

## Workflows deste repositório

- `.github/workflows/ci.yml` — `test` → (`sast_semgrep`, `sca_npm_audit`, `secrets_scan`, `iac_filesystem_scan`) → `build_and_scan_image`.
- `.github/workflows/terraform.yml` — `fmt`/`init`/`validate`/`plan` em PR e push em `terraform/**`; `apply` apenas manual (`workflow_dispatch` com `action=apply`).
- `.github/workflows/lint.yml` — workflow reutilizável (`workflow_call`) que roda `yamllint` com `.yamllint.yml` nos YAMLs de `.github/workflows/`, `k8s/` e `gitops/`. É chamado pelos dois workflows acima e também pode ser executado manualmente.

### Credenciais AWS sem access key no repo

1. Crie uma IAM Role com trusted entity `token.actions.githubusercontent.com` e condição de `sub` limitada a `repo:passosjoy/DevOps-SRE-SR-LAB:*`.
2. Anexe permissões mínimas (ex.: ECR push; para Terraform, apenas o necessário ao recurso gerenciado).
3. Guarde a ARN como secret `AWS_ROLE_ARN` (e ajuste `AWS_REGION` se necessário).
4. O workflow usa `id-token: write` + `aws-actions/configure-aws-credentials` para assumir a role via OIDC.

> Antes de um `apply` real, habilite o backend S3 em `terraform/versions.tf`. Com backend local, o state gerado no runner é descartado e o próximo `plan` quer recriar tudo.

## Exercícios

1. Rode o `ci.yml` e identifique em qual job cada ferramenta aparece.
2. Mude `BLOCK_SEVERITY` para `LOW,MEDIUM,HIGH,CRITICAL` e observe o impacto (pipeline mais rígido e ruidoso).
3. Volte `ignore-unfixed: true` e compare: o que deixa de falhar?
4. Configure `AWS_ROLE_ARN` e rode o `terraform.yml` em modo `plan` (sem apply).
5. Descreva a diferença entre "Jenkins fez `kubectl apply`" e "Argo CD sincronizou o Git" para outra pessoa.

## Checklist de fixação

- [ ] Sei explicar CI vs CD e por que Argo CD não substitui o CI
- [ ] Sei dizer o que `--severity` faz e o que `--exit-code`/`--error`/`--audit-level` fazem
- [ ] Sei listar os 4 tipos de scan do `ci.yml`
- [ ] Sei configurar OIDC com AWS sem access key no repositório
- [ ] Entendo por que o apply do Terraform é manual e com aprovação
