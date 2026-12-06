FROM jenkins/jenkins:lts
USER root
RUN apt-get update && \
    apt-get install -y --no-install-recommends docker-cli python3 python3-venv python3-pip curl && \
    rm -rf /var/lib/apt/lists/*
USER root
