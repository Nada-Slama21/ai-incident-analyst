# 🛡️ AI Incident Analyst

Plateforme automatisée d'analyse de logs de sécurité : elle collecte des logs depuis plusieurs sources, détecte les incidents grâce à l'IA, les classe selon **MITRE ATT&CK**, les croise avec les vulnérabilités connues et affiche le tout dans **Grafana**. L'ensemble est déployé avec **Docker, Kubernetes et CI/CD (GitHub Actions)**.

> Projet réalisé lors d'un stage d'été chez **Mobelite** (ENET'Com, Tunisie).

---

## 🎯 Le problème

Les serveurs produisent des milliers de lignes de logs par jour. Un analyste humain ne peut pas toutes les lire pour repérer une attaque, et les solutions SIEM commerciales sont coûteuses et complexes à déployer. Ce projet automatise cette surveillance, de la collecte jusqu'à l'alerte.

## 🧩 Ce que fait le projet

| Volet | Description |
|---|---|
| **Détection réactive** | Collecte multi-sources → détection d'attaques → analyse IA → stockage → alerte email |
| **Détection proactive** | Scan de vulnérabilités avec Nuclei, planifié toutes les 6 h |
| **Corrélation** | Une attaque détectée visait-elle une cible déjà connue comme vulnérable ? (jointure SQL sur la colonne `domaine`) |
| **Extension SIEM** | Suricata (NIDS) + Wazuh (HIDS/SIEM) intégrés comme source supplémentaire |
| **Déploiement** | Tous les composants applicatifs dans Kubernetes, avec build et déploiement automatiques |

## 🏗️ Architecture

```
Sources de logs                                     Visualisation
 ├─ Fichiers locaux ──┐                              ┌─ Grafana (dashboards)
 ├─ DVWA ─────────────┼─► Alloy ─► LOKI ─► n8n ─► PostgreSQL ─┤
 ├─ Honeypot Vercel ──┘ (via tunnel)        │                  └─ Flask /metrics ─► Prometheus
 └─ Suricata ► Wazuh ─► alerts.json ─► Alloy ┘
                                        (détection par règles → LLM → MITRE → géoloc)
```

**Pipeline d'analyse (n8n) :**
1. Lecture des logs dans Loki, avec anti-doublons
2. Détection par comptage d'IP : brute force, port scan, DDoS, credential stuffing
3. Premier avis IA (Qwen) : incident ou non ? sévérité ?
4. Classification MITRE ATT&CK en cascade : règles → mots-clés → LLM
5. Pour les incidents confirmés, analyse approfondie (cause, impact, scénario, recommandations)
6. Géolocalisation de l'IP, insertion dans PostgreSQL, alerte email

## 🛠️ Stack technique

- **Orchestration / IA :** n8n, Qwen Cloud, OpenRouter (Mistral)
- **Logs & monitoring :** Loki, Grafana Alloy, Prometheus, Grafana
- **Stockage / API :** PostgreSQL, Flask
- **Sécurité :** Nuclei, DVWA (cible de test), Suricata 7, Wazuh, honeypot web (Vercel + Cloudflare Tunnel)
- **DevOps :** Docker, Kubernetes (Minikube), GitHub Actions, GitHub Container Registry

## ✅ Résultats

- Pipeline complet fonctionnel de bout en bout : plus de 650 incidents analysés et stockés
- **18 workflows n8n** conservés après suppression forcée du Pod (persistance via PVC testée)
- Scan Nuclei sur DVWA : **21 résultats**, classés par sévérité et par technique MITRE
- Corrélation incidents ↔ vulnérabilités validée sur des données réelles
- Chaîne **Suricata → Wazuh → Loki → IA → PostgreSQL** validée avec une vraie alerte réseau
- **7 composants** déployés dans Kubernetes ; un simple `git push` déclenche le build des 2 images (backend, n8n) puis le déploiement

## 🚀 CI/CD

Le workflow `.github/workflows/docker-build.yml` contient 3 jobs :

| Job | Rôle |
|---|---|
| `build-and-push-backend` | Construit l'image Flask et la publie sur ghcr.io |
| `build-and-push-n8n` | Construit l'image n8n + Nuclei et la publie sur ghcr.io |
| `deploy` | Applique les manifestes `k8s/` via un runner self-hosted (Minikube étant local) |

## 📁 Structure du dépôt

```
ai-incident-analyst/
├── ai-incident-backend/   # API Flask + Dockerfile
├── n8n-custom/            # Dockerfile n8n + Nuclei
├── k8s/                   # Manifestes Kubernetes
└── .github/workflows/     # Pipeline CI/CD
```

## ▶️ Démarrage rapide

```powershell
# 1. Lancer Docker Desktop, puis le cluster
minikube start

# 2. Terminal dédié (laisser ouvert) : pont pour qu'Alloy lise les logs Windows
minikube mount C:\Users\<user>\Desktop:/mnt/desktop-logs

# 3. Déployer
kubectl apply -f k8s/
kubectl get pods

# 4. Ouvrir Grafana
minikube service grafana
```

> PostgreSQL tourne en natif sur la machine hôte (accès via `host.docker.internal`).

## 💡 Intérêt du projet

- Rapproche **détection réactive** (logs) et **détection proactive** (scan) dans un même outil
- Utilise l'IA avec des garde-fous : une détection par règles fiable prime sur le LLM
- Repose sur des briques open source, sans licence SIEM
- Démontre une démarche **DevOps** complète : conteneurs, orchestration, déploiement automatisé

## 👩‍💻 Auteure

**Nada Slama** : Élève ingénieure en télécommunications, ENET'Com
Encadrante : Malek Marzouki
