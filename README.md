<h1>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero_light.svg">
  <img src="assets/hero_light.svg" width="100%" alt="Adarsh Bhavimane · Associate Software Engineer · Backend, Cloud &amp; Applied AI">
</picture>
</h1>

[LinkedIn](https://www.linkedin.com/in/adarshbhavimane/) · [Email](mailto:bhatadarsh11@gmail.com) · Live demos [AegisHire](https://aegis-enterprise-onboarding.vercel.app/) / [NexAssess](https://nex-assess.vercel.app/)

I build systems that preserve where evidence came from, who can act on it, and which state changes it can authorize.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/telemetry_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/telemetry_light.svg">
  <img src="assets/telemetry_light.svg" width="100%" alt="Engineering telemetry covering the CI baseline, GitHub activity, featured stacks, and build focus">
</picture>

<details>
<summary>Telemetry evidence</summary>

**1,984 passing CI checks** in the baseline audited on December 2, 2026. AegisHire contributes 696 backend and 307 frontend checks, NexAssess contributes 888 Jest checks, and NexusRank contributes 93 pytest checks. The baseline counts each suite once and excludes overlapping PostgreSQL runs, skipped checks, and separate browser verification.

The stack summary counts the primary implementation of each featured system. GitHub activity uses a dated window of 365 complete UTC days. The streak counts consecutive contribution days through the window end. The build focus reflects the verified application lifecycle and evidence work.

</details>

## Engineered systems

### AegisHire Enterprise

Hiring and onboarding platform that carries one application from review and adaptive voice interviews through a human hiring decision, offer signing, identity verification, and IT provisioning.

Each application owns its decision, signed offer, and clearance. The current offer receipt unlocks identity verification. Provisioning requires both that receipt and identity clearance. Reissuing the offer requires a fresh signature.

Private source · [Live demo](https://aegis-enterprise-onboarding.vercel.app/)

<details>
<summary>RFC · Application state and evidence</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/aegishire_arch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/aegishire_arch_light.svg">
  <img src="assets/aegishire_arch_light.svg" width="100%" alt="Interview and committee evidence inform an application-specific human decision. The current signed offer unlocks identity review. Clearance and a current receipt are required for IT provisioning.">
</picture>

- **Application-scoped lifecycle.** Role checks and application locks protect concurrent decisions. A candidate with two applications cannot carry an interview, signature, or clearance from one into the other.
- **Revision-bound approvals.** The committee recommendation cites the application dossier. An authorized human records the decision against the reviewed evidence, and offer and identity gates check the current receipt and evidence revisions.
- **Adaptive interviews with explicit monitoring coverage.** The role-band rubric guides question selection. Browser signals record coverage so reviewers can distinguish observed behavior from gaps in assessment.

**Verification.** CI passed 696 backend checks per debug mode, 307 frontend checks, and 260 targeted PostgreSQL parity checks. The backend matrix had one PostgreSQL-only skip per mode. The pipeline verifies Alembic upgrades, frontend lint/build, and a 350 MB backend container budget. Backend lifecycle integration is covered by pytest.

</details>

### NexAssess

Assessment platform that keeps exam authority, grading, and proctoring review on the server while candidates can recover drafts and submit reliably.

The server enforces tenant and role boundaries and keeps hidden tests off the client. Staff review receives browser-generated proctoring signals as unverified evidence. If automated text grading fails, the grade stays pending for review.

Private source · [Live demo](https://nex-assess.vercel.app/)

<details>
<summary>RFC · Submission integrity and staff review</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/nexassess_arch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/nexassess_arch_light.svg">
  <img src="assets/nexassess_arch_light.svg" width="100%" alt="The server authorizes the candidate session and records the submission before grading. Unverified browser evidence is routed to staff review, alongside cases where text grading stays pending.">
</picture>

- **Server-owned execution.** Hidden grading tests stay behind the API. Tenant, role, and session checks protect assessment operations and results.
- **Durable progress.** Draft recovery and idempotent submission address different failure points. The server retains authority over the attempt and final submission.
- **Separate integrity evidence from grading.** Monitoring requires consent. Client signals can request review and cannot auto-terminate an attempt. AI provider failure leaves text grading pending.

**Verification.** v8.1.0 CI passed lint, TypeScript, production build, and 888 Jest checks with 70 PostgreSQL checks skipped. Release verification exercised 958 Jest checks with disposable PostgreSQL and 18 Chromium Playwright checks, including two authentication setups.

</details>

### NexusRank

Local-first keyword rank tracker that records provider, fallback, and coverage alongside each observation so rankings can be compared on comparable terms.

The app labels simulated and incomplete results. Historical movement requires compatible settings, the same source and fallback behavior, and complete coverage. Older rows retain unknown provenance after migration.

[Public repository](https://github.com/bhatadarsh/keyword-rank-tracker) · [CI workflow](https://github.com/bhatadarsh/keyword-rank-tracker/actions/workflows/ci.yml) · [Verified run](https://github.com/bhatadarsh/keyword-rank-tracker/actions/runs/45038087601)

<details>
<summary>RFC · Provider provenance and comparable history</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/nexusrank_arch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/nexusrank_arch_light.svg">
  <img src="assets/nexusrank_arch_light.svg" width="100%" alt="Spreadsheet input creates a scan job. Provider results enter an observation record with source and coverage. Comparable observations feed history and exports.">
</picture>

- **Substitute data is explicit.** Simulation fallback is opt-in. Rows and exports carry source and coverage, and mixed-source data has no combined visibility score.
- **One validator for preview and submit.** CSV/XLSX processing enforces a 5 MiB upload limit, 2,000 rows, 20 columns, and a 50 MiB expanded-workbook limit. Submission revalidates the input.
- **Local-first recovery.** SQLite and a single application instance keep setup small. Job-scoped polling cancels obsolete requests, and scan URLs preserve navigation and filters.

**Verification.** CI passed 93 backend checks, Oxlint, and TypeScript/Vite build. The additive SQLite migration retains legacy observations and marks their source as unknown.

</details>

### AWS EKS + SRE Observability

An infrastructure lab covering a three-tier workload on AWS and a companion observability exercise.

Terraform defines the VPC, managed EKS node groups, and Cluster Autoscaler. The AWS Load Balancer Controller configures an ALB to route traffic to a React and Node.js workload backed by MongoDB. The observability lab uses Jenkins to start Node Exporter, Prometheus, and Grafana.

Private source · Infrastructure lab

<details>
<summary>RFC · Infrastructure and monitoring boundaries</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/eks_sre_arch_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/eks_sre_arch_light.svg">
  <img src="assets/eks_sre_arch_light.svg" width="100%" alt="Two separate labs. AWS ALB ingress routes to a workload on EKS with MongoDB. In the observability lab, Jenkins launches the stack and Prometheus scrapes Node Exporter for host metrics.">
</picture>

- **Infrastructure and workload have separate lifecycles.** Terraform manages the network and cluster. A Helm release installs the AWS Load Balancer Controller, while Kubernetes manifests describe the application and database.
- **Autoscaling is scoped to nodes.** Cluster Autoscaler uses an IAM role for its Kubernetes service account. The checked workload uses fixed pod replica counts.
- **Host metrics are the observed surface.** Prometheus scrapes itself and Node Exporter. The companion alert files define CPU, memory, disk, and test rules and a separate Slack routing configuration.

**Evidence scope.** Terraform, Kubernetes, Jenkins, and Prometheus configuration. The traffic and observability paths belong to separate labs.

</details>

## Systems & capabilities

| Domain | Core stack | Verified in |
| --- | --- | --- |
| Backend and data | FastAPI, SQLAlchemy, PostgreSQL, Alembic | AegisHire Enterprise |
| Assessment integrity | Next.js, TypeScript, Prisma, Supabase PostgreSQL, Jest, Playwright | NexAssess |
| Applied AI and evidence | LangGraph, Groq, browser MediaPipe | AegisHire Enterprise |
| Data ingestion and results | FastAPI, SQLite, React 19, TypeScript, Tailwind CSS | NexusRank |
| Cloud infrastructure and observability | AWS EKS, Terraform, Kubernetes, Helm, Prometheus, Grafana, Jenkins | AWS EKS + SRE Observability lab |

## Engineering index

| Repository | Focus | Stack | Link |
| --- | --- | --- | --- |
| Automated-Pipeline-Debugger | Airflow failure intake and incident triage | FastAPI, Celery, Redis, OpenAI, Slack | [Source](https://github.com/bhatadarsh/Automated-Pipeline-Debugger) |
| NL2SQL-Task | Natural-language analytics prototype | Python, Gemini, BigQuery, SQLite, Streamlit | [Source](https://github.com/bhatadarsh/NL2SQL-Task) |
| elk-nginx-monitoring | Containerized log collection and visualization | Docker Compose, Nginx, Filebeat, Elasticsearch, Kibana | [Source](https://github.com/bhatadarsh/elk-nginx-monitoring) |
| Vehicle-licence-detection | Plate detection and OCR prototype | Python, OpenCV, Haar Cascade | [Source](https://github.com/bhatadarsh/Vehicle-licence-detection) |
| FactFuse | Transcript summarization and model-based scoring | Flask, YouTube Transcript API, Hugging Face Transformers | [Source](https://github.com/bhatadarsh/FactFuse-A-Youtube-Transcript-Summarizer) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider_light.svg">
  <img src="assets/divider_light.svg" width="100%" alt="">
</picture>

Open to engineering discussions, architecture reviews, and collaboration.

[GitHub](https://github.com/bhatadarsh) · [LinkedIn](https://www.linkedin.com/in/adarshbhavimane/) · [Email](mailto:bhatadarsh11@gmail.com) · [AegisHire](https://aegis-enterprise-onboarding.vercel.app/) · [NexAssess](https://nex-assess.vercel.app/)
