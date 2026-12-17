# Multi-stage: a stage final nao inclui npm/npx (e o tar antigo empacotado nele).
# A app nao tem dependencias externas, so precisa do binario node em runtime.
FROM node:26.15.0-alpine AS base

WORKDIR /app
ENV NODE_ENV=production

# Copia apenas o necessario
COPY package.json ./
COPY src ./src

# Usuario nao-root (hardening)
RUN addgroup -S app && adduser -S app -G app

FROM base AS runtime

# Remove npm/npx e o node_modules interno do npm (node-tar antigo => 22 CVEs HIGH).
# A app nao usa npm em runtime; isso reduz superficie de ataque e o resultado do Trivy.
USER root
RUN rm -rf /usr/local/lib/node_modules/npm \
    && rm -f /usr/local/bin/npm /usr/local/bin/npx
USER app

EXPOSE 3000

# Healthcheck (útil localmente; no K8s use probes)
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:3000/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["node", "src/index.js"]
