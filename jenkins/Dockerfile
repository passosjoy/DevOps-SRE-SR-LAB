# Imagem do Jenkins do lab com o que o pipeline precisa:
# - libatomic1: dependencia do Node baixado pelo plugin NodeJS
# - docker CLI: o Jenkins usa o socket do Docker do host (/var/run/docker.sock)
#
# Build:  docker build -t jenkins-lab:local jenkins
# Run:    docker run -d --name jenkins-lab -u root \
#           -p 9090:8080 -p 50000:50000 \
#           -v jenkins_home:/var/jenkins_home \
#           -v /var/run/docker.sock:/var/run/docker.sock \
#           jenkins-lab:local
#
# -u root: o socket do Docker Desktop pertence a root:<gid variavel> (ex.: 1001)
# com modo 660. Rodar como root garante acesso ao daemon sem depender do gid.

FROM docker:27-cli AS dockercli

FROM jenkins/jenkins:lts-jdk17

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker

# Jenkins roda como root (-u root) e o volume jenkins_home pode ter arquivos
# com dono jenkins (uid 1000). Evita "dubious ownership" do git no workspace.
RUN git config --system --add safe.directory '*'

USER jenkins
