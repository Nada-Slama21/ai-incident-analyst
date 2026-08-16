FROM alpine:latest AS builder

RUN apk add --no-cache curl unzip git

RUN URL=$(curl -s https://api.github.com/repos/projectdiscovery/nuclei/releases/latest | grep -o "https://[^\"]*linux_amd64\.zip" | head -n 1) && \
    curl -L "$URL" -o /tmp/nuclei.zip && \
    mkdir -p /tmp/bin && \
    unzip /tmp/nuclei.zip -d /tmp/bin && \
    chmod +x /tmp/bin/nuclei

RUN git clone --depth 1 https://github.com/projectdiscovery/nuclei-templates.git /tmp/nuclei-templates

FROM docker.n8n.io/n8nio/n8n:latest

USER root

COPY --from=builder /tmp/bin/nuclei /usr/local/bin/nuclei
COPY --from=builder /tmp/nuclei-templates /home/node/nuclei-templates

RUN chown -R node:node /home/node/nuclei-templates

USER node
