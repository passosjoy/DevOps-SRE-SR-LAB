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

Este lab usa uma imagem própria (`jenkins/Dockerfile`) porque o pipeline precisa de **Docker CLI** e de **`libatomic1`** (dependência do Node baixado pelo plugin NodeJS). A imagem também configura `git safe.directory '*'`, necessário porque o container roda como root e o volume `jenkins_home` tem arquivos com dono `jenkins` (uid 1000).

```bash
docker build -t jenkins-lab:local jenkins

docker run -d --name jenkins-lab --restart unless-stopped -u root \
  -p 9090:8080 -p 50000:50000 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock \
  jenkins-lab:local
```

- `-u root`: o socket do Docker Desktop é `root:<gid>` com modo `660`; rodar como root evita `permission denied` no `/var/run/docker.sock`.
- `-v /var/run/docker.sock`: o stage `docker build` do pipeline usa o daemon do host (a imagem `sre-lab-app:<sha>` fica visível no host).
- `-v jenkins_home`: preserva jobs, plugins, ferramentas e builds entre recriações do container.

Use `docker stop jenkins-lab` / `docker start jenkins-lab` para parar/iniciar. Evite `docker rm` (a menos que queira recriar) — `rm` apaga o container (o volume nomeado só é apagado se você usar `docker rm -v` ou remover o volume).

Depois:

```bash
docker ps --filter "name=jenkins-lab"
docker logs -f jenkins-lab
```

Acesse: [`http://localhost:9090`](http://localhost:9090).

Se for a primeira inicialização desse volume, pegue a senha:

```bash
docker exec jenkins-lab cat /var/jenkins_home/secrets/initialAdminPassword
```

## Plugins usados neste lab (o que tive que incluir)

O `jenkins/Jenkinsfile` usa recursos que dependem de plugins. No Jenkins deste lab, eles vieram em dois grupos:

### Já instalados no setup (pacote "Suggested plugins")

| Plugin (ID) | Versão no lab | Para que o pipeline usa |
|---|---|---|
| Git (`git`) + Git client (`git-client`) | 5.11.1 / 6.7.3 | `checkout scm` e leitura do `Jenkinsfile` via SCM |
| Pipeline: Declarative (`pipeline-model-definition`) | 2.2296.vdf475b_647b_d8 | sintaxe `pipeline { stages { ... } }` |
| Pipeline: Groovy (`workflow-cps`) | 4400.v300cf4f6cef5 | execução do Pipeline |
| Pipeline: Job (`workflow-job`) | 1571.1585.v21fce07cd04d | job do tipo Pipeline |
| Pipeline: Basic Steps (`workflow-basic-steps`) | 1098.v808b_fd7f8cf4 | `sh`, `dir`, `echo`, `error` etc. |
| Pipeline: SCM Step (`workflow-scm-step`) | 487.v41313a_96b_65d | `checkout scm` |
| Pipeline: Nodes and Processes (`workflow-durable-task-step`) | 1479.v56e587f413a_7 | execução de `sh` nos agentes |
| Pipeline: Model API/Extensions (`pipeline-model-api`, `pipeline-model-extensions`) | 2.2296.vdf475b_647b_d8 | suporte ao declarativo |
| Credentials (`credentials`) + Credentials Binding (`credentials-binding`) + Plain Credentials (`plain-credentials`) | 1511.v2e3cb_0008ef0 / 728.v902a_273b_8947 / 199.v9f8e1f741799 | `withCredentials` para ECR/AWS (quando habilitado) |
| Timestamper (`timestamper`) | 1.30 | opção `options { timestamps() }` |

### Instalados manualmente

| Plugin (ID) | Versão no lab | Por quê |
|---|---|---|
| **NodeJS** (`nodejs`) | 1.6.6 | `tools { nodejs 'nodejs' }` e instalação automática do Node no agente |
| **Docker Pipeline** (`docker-workflow`) + `docker-plugin` | 653.v2f2c08eff0ec | opcional: steps nativos `docker.build()`/`docker.image()`. **O Jenkinsfile atual não usa** — o build é via `sh 'docker build ...'`, então só instale se for usar esses steps |

> **Atenção ao nome:** em **Manage Jenkins → Tools → NodeJS installations**, o campo **Name** tem que ser exatamente `nodejs` (é o valor usado em `tools { nodejs 'nodejs' }`). A versão do **Node** (ex.: 20.x LTS ou 26.15.1) é escolhida dentro dessa instalação e é independente da versão do plugin (1.6.6).

### Como instalar um plugin

1. **Manage Jenkins → Plugins → Available plugins**.
2. Busque pelo nome (ex.: `NodeJS`, `Docker Pipeline`, `Timestamper`).
3. Marque **Install** e reinicie o Jenkins quando solicitado.
4. Para o NodeJS: **Manage Jenkins → Tools → NodeJS installations → Add NodeJS**, **Name** `nodejs`, marque **Install automatically** e escolha a versão do Node.

### Pré-requisitos que não são plugins

| Item | Por quê |
|---|---|
| Docker CLI na imagem do Jenkins | stage `Build Docker Image` executa `docker build` |
| `/var/run/docker.sock` montado | acesso ao daemon do host |
| `libatomic1` | o binário do Node baixado pelo plugin falha com `error while loading shared libraries: libatomic.so.1` sem ela |
| `git config --system --add safe.directory '*'` | evita `fatal: not in a git directory` / *dubious ownership* com Jenkins rodando como root |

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
3. Na 1ª execução o Jenkins lê o `Jenkinsfile` e registra os parâmetros (`ENABLE_PUBLISH`, `RUN_DEPLOY`, `FAIL_ON_HIGH`). Nas próximas execuções pode aparecer **Build with Parameters** (Construir com parâmetros).

---

### **4) O que esperar (importante)**

- O `Jenkinsfile` do lab está em `jenkins/Jenkinsfile` e faz `checkout scm` + stages de SAST/SCA/build/scan/push/deploy (exemplo).
- Jenkins e GitHub Actions resolvem o mesmo problema (CI/CD) com modelos diferentes: Jenkins é um orquestrador de jobs; no caminho moderno do lab, o CI efetivo é o GitHub Actions e o CD é o Argo CD (veja [`09-github-actions-e-gitops.md`](#orca-native-chat-file=docs%2F09-github-actions-e-gitops.md)).
- Push e deploy no Jenkins são **opt-in**: `ENABLE_PUBLISH=false` por padrão (sem AWS, nada é publicado), e `RUN_DEPLOY=false` — veja `docs/09-github-actions-e-gitops.md`.
- O Jenkins local **não tem build automático** (sem `pollSCM`/webhook): rode manualmente com **Build Now**.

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

**Evidências — Jenkins local (Prints 06–12 da galeria em notes.md):**

![](orca-paste-1797578146519-628b1524-30fa-40f6-a9a3-ce0a3efed2a9.png)

![](orca-paste-1797578170973-bf1163a5-483e-4948-8eb9-20e2f94b6980.png)

![](orca-paste-1797578225344-50a41cac-fa54-4563-b74f-1b7885b69af2.png)

![](orca-paste-1797578297070-432b9820-3b26-4882-87fb-5156c22be617.png)

![](orca-paste-1797578425086-62686cf3-d6eb-405a-9c01-76a7edd49393.png)

![](orca-paste-1797578468909-c65d53b4-8a64-4b0c-bce2-1b3e04180ab6.png)

![](orca-paste-1797578681604-7a010418-7220-4c70-a886-8554ad0af6cb.png)



## Checklist de fixação

- [ ] Sei explicar cada stage do Jenkinsfile
- [ ] Sei onde colocar SAST/SCA/scan de imagem
- [ ] Sei usar credenciais do Jenkins sem vazar segredo
- [ ] Sei o que é uma shared library Groovy
- [ ] Sei por que imagem deve ser imutável entre ambientes

## **Observação**

O Jenkins aqui seria o mesmo de usar o GitHub Actions. Neste Lab você não precisará manter Jenkins local rodando, e o runner do GitHub já vem com Node/Docker.

Existe um workflow equivalente ao `jenkins/Jenkinsfile` em [`.github/workflows/ci.yml`](#orca-native-chat-file=.github%2Fworkflows%2Fci.yml):

- **Trigger:** `push`/`pull_request` na `main` + execução manual (`workflow_dispatch`)
- **Jobs:** `test` (Node.js lint/test) → `sast_semgrep` (Semgrep) + `sca_npm_audit` (npm audit) → `build_and_scan_image` (docker build + Trivy HIGH/CRITICAL)
- **Deploy EKS:** deixe comentado como exemplo (exige secrets/OIDC AWS e cluster real)



&nbsp;

&nbsp;