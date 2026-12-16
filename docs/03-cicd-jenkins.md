# 03 — CI/CD com Jenkins + Groovy

## Conceitos-chave

- **Pipeline declarativo**: estrutura previsível (`pipeline { stages { ... } }`).
- **Stages típicos**: checkout -&gt; build -&gt; test -&gt; SAST -&gt; SCA -&gt; build image -&gt; scan image -&gt; push -&gt; deploy.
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

Use `docker stop jenkins-lab` / `docker start jenkins-lab` para parar/iniciar. Evite `docker rm` (a menos que queira recriar) — `rm` apaga o container (o volume nomeado só é apagado se você usar `docker rm -v` ou remover o volume)

Depois:

```bash
docker ps --filter "name=jenkins-lab"
docker logs -f jenkins-lab

```

Acesse: [`http://localhost:8080`](http://localhost:9090).

Se for a primeira inicialização desse volume, pegue a senha:

```bash
docker exec jenkins-lab cat /var/jenkins_home/secrets/initialAdminPassword
```

### **1) Criar o job**

1. No painel, clique em **New Item** (Novo item).
2. Nome: `sre-lab-pipeline` (ou outro).
3. Tipo: selecione **Pipeline**.
4. Clique em **OK**.

---

### **2) Configurar (Pipeline from SCM)**

Na página de configuração do job:

1. **General (Geral)**
   - (Opcional) Description: `Pipeline do lab DevOps/SRE`.
   - Você pode deixar as demais opções padrão.
2. **Pipeline** (role até a seção “Pipeline”)
   - **Definition**: selecione `Pipeline script from SCM`.
   - **SCM**: selecione `Git`.
   - **Repository URL**:  
     [`https://github.com/passosjoy/DevOps-SRE-SR-LAB.git`](https://github.com/passosjoy/DevOps-SRE-SR-LAB.git)
   - **Credentials**: deixe `- none -` (repo público). *(Se fosse privado, adicionaria credencial aqui.)*
   - **Branches to build** &gt; **Branch Specifier**:  
     `*/main`
   - **Script Path**:  
     `jenkins/Jenkinsfile`
3. Clique em **Save** (Salvar).

---

### **3) Executar**

1. Na página do job, clique em **Build Now** (Construir agora).
2. Clique no número do build (ex.: `#1`) no canto esquerdo > **Console Output** (Saída do console) para acompanhar os logs.
3. Na 1ª execução o Jenkins lê o `Jenkinsfile` e registra os parâmetros (`RUN_DEPLOY`, `FAIL_ON_HIGH`). Nas próximas execuções pode aparecer **Build with Parameters** (Construir com parâmetros).

---

### **4) O que esperar (importante)**

- O `Jenkinsfile` do lab está em `jenkins/Jenkinsfile` e faz `checkout scm` + stages de teste/scan/build/deploy (exemplo).
- O Jencins Substitui todos os workflows de CI/CD do github unificando as mudanças nas suas pipelines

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

![](orca-paste-1797445168679-cebd581e-7b89-4987-8ba6-6acff87c3fe3.png)

Agente instalado  cluster

![](orca-paste-1797445284362-57eab6e5-3468-4a32-8fba-ae84f01872c6.png)

## Checklist de fixação

- [x] Sei explicar cada stage do Jenkinsfile
- [x] Sei onde colocar SAST/SCA/scan de imagem
- [x] Sei usar credenciais do Jenkins sem vazar segredo
- [x] Sei o que é uma shared library Groovy
- [x] Sei por que imagem deve ser imutável entre ambientes

## **Observação**

O Jenkis aqui seria o mesmo de usar o GitHub Actions . Neste Lab você não precisará manter Jenkins local rodando, e o runner do GitHub já vem com Node/Docker.

Existe um workflow equivalente ao `jenkins/Jenkinsfile` em [`.github/workflows/ci.yml`](#orca-native-chat-file=.github%2Fworkflows%2Fci.yml):

- **Trigger:** `push`/`pull_request` na `main` + execução manual (`workflow_dispatch`)
- **Jobs:** `test` (Node.js lint/test) → `sast_semgrep` (Semgrep) + `sca_npm_audit` (npm audit) → `build_and_scan_image` (docker build + Trivy HIGH/CRITICAL)
- **Deploy EKS:** deixe comentado como exemplo (exige secrets/OIDC AWS e cluster real)



&nbsp;

&nbsp;