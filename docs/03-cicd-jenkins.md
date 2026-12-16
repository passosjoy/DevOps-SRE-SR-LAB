# 03 — CI/CD com Jenkins + Groovy

## Conceitos-chave
- **Pipeline declarativo**: estrutura previsível (`pipeline { stages { ... } }`).
- **Stages típicos**: checkout -> build -> test -> SAST -> SCA -> build image -> scan image -> push -> deploy.
- **Shift-left security**: falhar cedo (antes de publicar/deployar).
- **Artefato imutável**: mesma imagem promovida entre ambientes.
- **Credenciais**: usar Jenkins Credentials (nunca hardcode).
- **Shared Library**: reutiliza lógica Groovy entre pipelines.

## O que este lab implementa
- `jenkins/Jenkinsfile`: pipeline declarativo com stages de qualidade e segurança.
- `jenkins/shared-library/vars/notifySlack.groovy`: exemplo de step reutilizável.
- `jenkins/shared-library/vars/trivyScan.groovy`: exemplo de wrapper de scan.

## Fluxo do pipeline (Jenkinsfile)
1. **Checkout** do código
2. **Install/Test** da app Node.js
3. **SAST** (ex.: Semgrep) — análise estática do código
4. **SCA** (ex.: `npm audit` / Trivy fs) — vulnerabilidades em dependências
5. **Build Docker image**
6. **Container Image Scan** (ex.: Trivy image) — CVEs na imagem
7. **Push** para ECR (somente branch principal)
8. **Deploy** no EKS via kubectl/helm (somente branch principal)

## Executando Jenkins local (para estudo)
```bash
docker run --name jenkins-lab -p 8080:8080 -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home jenkins/jenkins:lts-jdk17
```
Depois: instale plugins (Pipeline, Docker, Credentials, Git) e crie um job Multibranch/Pipeline apontando para este repo.

## Exercícios
1. **Leitura:** identifique no Jenkinsfile onde o pipeline falha por vulnerabilidade.
2. **Gate:** altere o threshold de severidade (ex.: falhar só em CRITICAL) e discuta o risco.
3. **Parâmetro:** adicione um parâmetro `DEPLOY_ENV` (dev/stage/prod).
4. **Credenciais:** explique como injetar `AWS_ACCESS_KEY_ID` com segurança (e por que preferir role/IRSA/agent IAM).
5. **Groovy:** crie uma função na shared library para padronizar o nome da imagem.
6. **Promoção:** modifique o pipeline para promover a mesma imagem (sem rebuild) para stage.

## Boas práticas
- Timeout por stage; `post` sempre com limpeza (`cleanWs()`).
- Não rodar deploy em PR; usar aprovação manual para produção.
- Versionar imagens por SHA do commit (imutabilidade).
- Cache de dependências com cuidado (não esconder falhas).
- Logs claros e artefatos de evidência (relatórios de scan).

## Checklist de fixação
- [ ] Sei explicar cada stage do Jenkinsfile
- [ ] Sei onde colocar SAST/SCA/scan de imagem
- [ ] Sei usar credenciais do Jenkins sem vazar segredo
- [ ] Sei o que é uma shared library Groovy
- [ ] Sei por que imagem deve ser imutável entre ambientes