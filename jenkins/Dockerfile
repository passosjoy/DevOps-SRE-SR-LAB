# Imagem do Jenkins do lab com o que o pipeline precisa:
# - libatomic1: dependencia do Node baixado pelo plugin NodeJS
# - docker CLI: o Jenkins usa o socket do Docker do host (/var/run/docker.sock)
#
# Build:  docker build -t jenkins-lab:local jenkins
# Run:    docker run -d --name jenkins-lab --group-add 0 \
#           -p 9090:8080 -p 50000:50000 \
#           -v jenkins_home:/var/jenkins_home \
#           -v /var/run/docker.sock:/var/run/docker.sock \
#           jenkins-lab:local
#
# --group-add 0: o socket e root:root 660; o usuario jenkins (uid 1000)
# precisa do grupo root para falar com o daemon do host.

FROM docker:27-cli AS dockercli

FROM jenkins/jenkins:lts-jdk17

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker

USER jenkins
