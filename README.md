<h1 align="center">Ahmed Ihsan</h1>

<p align="center">
  <b>Software engineer · Machine learning for cybersecurity</b><br>
  Intrusion detection · ML-assisted security testing · Local-LLM agents · Full-stack products
</p>

<p align="center">
  <a href="https://ahmed-ihsan.github.io/Ahmed.Ihsan.io/"><img alt="Website" src="https://img.shields.io/badge/Website-portfolio-0A66C2?style=flat-square"></a>
  <a href="https://linkedin.com/in/ahmed-ihsan-690a82201"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-ahmed--ihsan-0A66C2?style=flat-square&logo=linkedin&logoColor=white"></a>
  <a href="https://www.kaggle.com/ahmedihsan"><img alt="Kaggle" src="https://img.shields.io/badge/Kaggle-Notebooks%20Expert-20BEFF?style=flat-square&logo=kaggle&logoColor=white"></a>
  <a href="mailto:demha1245@gmail.com"><img alt="Email" src="https://img.shields.io/badge/Email-demha1245%40gmail.com-555?style=flat-square&logo=gmail&logoColor=white"></a>
</p>

---

I design and ship machine-learning systems for network defence: real-time intrusion detection, ML-assisted vulnerability scanning, and detectors evaluated against zero-day attacks. I also build full-stack business products and IoT devices end to end.

- 🛡️ **Focus:** anomaly-based intrusion detection, explainable alerts (SHAP), defensive web security testing
- 🤖 **Also building:** offline LLM agents with LangGraph, Ollama and retrieval (RAG)
- 🧪 **How I work:** spec-driven and AI-assisted (Claude Code, OpenSpec), with automated tests and CI as the quality gate
- 📍 Baghdad, Iraq · Arabic (native), English (working proficiency)

## Featured work

### Security and machine learning

| Project | What it does | Stack |
|---|---|---|
| **mini-NIDS** | Real-time network intrusion detector: 59-feature flows scored by a fusion of four unsupervised models, integrity-checked model loading, explained alerts, Suricata/Zeek hooks | Python · scikit-learn · Scapy · systemd |
| **HybridIDS** (research paper) | Two-stage IDS: XGBoost for known traffic, anomaly ensemble for low-confidence flows. Weighted F1 0.998 on CICIDS2017; 83.6% detection on attack families held out of training | XGBoost · PyTorch · SHAP |
| **WebTesterV7** | Defensive web scanner with a 21-stage pipeline (SQLi, XSS, SSRF, IDOR, TLS…), XGBoost risk ranking and SARIF/HTML/PDF reports | Python · XGBoost · Docker |
| **Botnet traffic classifier** | VAE-encoder + MLP ensemble classifying IoT traffic into 11 classes, served over REST and WebSockets, with a local-LLM analyst writing incident reports | TensorFlow · FastAPI · Ollama |

<sub>These repositories are private; code and demos are available on request.</sub>

### Open-source projects

| Project | What it does | Stack |
|---|---|---|
| [**LTar**](https://github.com/Ahmed-Ihsan/LTar) | Offline Arabic–English legal translator: Translator and Auditor agents in a LangGraph loop, grounded by ChromaDB retrieval and a deterministic legal glossary | Python · LangGraph · Ollama |
| [**project-management-MVP**](https://github.com/Ahmed-Ihsan/project-management-MVP) | Arabic-first project management system with RBAC, task boards, offline sync and Playwright e2e tests | NestJS · Prisma · React |
| [**Pharmacies-MVP**](https://github.com/Ahmed-Ihsan/Pharmacies-MVP) | Drug catalogue, inventory and point of sale with a layered service architecture and migrations | FastAPI · SQLAlchemy · React |
| [**Dental-clinic-MVP**](https://github.com/Ahmed-Ihsan/Dental-clinic-MVP) | Right-to-left clinic system: patients, appointments, billing, payroll and instalments | Flask · React |
| [**inventory-MVP**](https://github.com/Ahmed-Ihsan/inventory-MVP) | Instalment sales and stock platform with JWT auth and barcode/QR scanning, shipped as Docker image and Windows executable | FastAPI · React · Docker |
| [**Game-space**](https://github.com/Ahmed-Ihsan/Game-space) | 3D browser space-combat game with voxel planets and a WebSocket multiplayer server | TypeScript · React Three Fiber |

## Tech stack

| Area | Tools |
|---|---|
| **Languages** | Python · TypeScript/JavaScript · C/C++ · SQL |
| **Machine learning** | scikit-learn · XGBoost · PyTorch · TensorFlow/Keras · SHAP · Optuna · OpenCV · YOLO |
| **AI agents** | LangGraph · Ollama · ChromaDB (RAG) |
| **Security** | Scapy · PyShark · CICFlowMeter · Suricata · Zeek · Nmap · Nuclei · OWASP ZAP · ELK · MITRE ATT&CK · YARA |
| **Backend** | FastAPI · Flask · NestJS · Django · SQLAlchemy · Prisma · PostgreSQL |
| **Frontend** | React · Vite · Tailwind CSS · i18next (RTL) · Three.js |
| **Delivery** | Docker · GitHub Actions · nginx · systemd · pytest · Vitest · Playwright |
| **IoT** | Arduino · ESP32/ESP8266 · MQTT |

## Highlights

- 🏅 **Kaggle Notebooks Expert** · 5 medals · peak global rank 3,167 · BirdCLEF 2024: 505th of 974 teams (solo)
- 🎓 **B.Sc. Computer Technology Engineering**, Al-Hikma University College, Baghdad
- 📜 Google Cloud: Introduction to Responsible AI · SkillUp: Mastering TensorFlow, Cyber Security

---

<p align="center"><i>Open to roles in ML security, detection engineering and backend engineering. Reach me by <a href="mailto:demha1245@gmail.com">email</a> or <a href="https://linkedin.com/in/ahmed-ihsan-690a82201">LinkedIn</a>.</i></p>
