<picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero_dark.svg"><img src="assets/hero_light.svg" width="100%" alt="Adarsh Bhavimane — Associate Software Engineer"></picture>

I build software for the awkward moments: an offer changes after signing, an exam submission gets retried, two search providers disagree.

[LinkedIn](https://www.linkedin.com/in/adarshbhavimane/) · [Gmail](mailto:bhatadarsh11@gmail.com)

## Selected builds

<p>
<a href="https://aegis-enterprise-onboarding.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/aegishire_arch_dark.svg"><img src="assets/aegishire_arch_light.svg" width="360" alt="AegisHire Enterprise · Hiring &amp; onboarding. A signature belongs to one offer. Change the offer, and it needs a new signature. FastAPI  /  PostgreSQL"></picture></a>
<a href="https://nex-assess.vercel.app/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/nexassess_arch_dark.svg"><img src="assets/nexassess_arch_light.svg" width="360" alt="NexAssess · Assessment platform. An interrupted exam isn’t a lost exam. Recover the draft. Retry without submitting twice. Next.js  /  TypeScript"></picture></a>
<a href="https://github.com/bhatadarsh/keyword-rank-tracker"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/nexusrank_arch_dark.svg"><img src="assets/nexusrank_arch_light.svg" width="360" alt="NexusRank · Local-first rank tracker. Did the rank move, or did the source change? Compare scans only when their coverage matches. FastAPI  /  SQLite"></picture></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/eks_sre_arch_dark.svg"><img src="assets/eks_sre_arch_light.svg" width="360" alt="AWS EKS + SRE · Infrastructure &amp; observability lab. One lab runs a three-tier app on EKS. Another turns host metrics into Grafana panels. Terraform  /  Prometheus"></picture>
</p>

**Try the demos:** [AegisHire Enterprise](https://aegis-enterprise-onboarding.vercel.app/) · [NexAssess](https://nex-assess.vercel.app/)　 **Read the code:** [NexusRank](https://github.com/bhatadarsh/keyword-rank-tracker)

<details>
<summary>Four decisions behind the builds</summary>

- **AegisHire Enterprise:** I tied hiring decisions, signatures and identity checks to the application, not the candidate. A person can apply twice without one offer unlocking onboarding for the other.
- **NexAssess:** A failed AI grading call leaves an answer pending for staff review. It doesn’t turn a provider outage into a student’s zero.
- **NexusRank:** I store the provider and coverage with each observation. Simulated results are labelled, and older records with unknown sources stay unknown.
- **AWS EKS + SRE Observability Lab:** Terraform defines the cluster; Kubernetes manifests describe the workload. In a separate monitoring lab, Prometheus scrapes Node Exporter and Grafana displays the host metrics.

</details>

## Test bench

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/telemetry_dark.svg"><img src="assets/telemetry_light.svg" width="100%" alt="CI baseline: 1,984 passing checks. Dated GitHub contribution snapshot alongside."></picture>

<details>
<summary>What counts toward the 1,984?</summary>

On December 2, 2026, AegisHire passed **696 backend + 307 frontend** checks, NexAssess passed **888 Jest** checks, and NexusRank passed **93 pytest** checks. Each suite counts once; skips, overlapping PostgreSQL runs and separate browser checks aren’t added.

</details>

<details>
<summary>More public builds</summary>

- [Automated Pipeline Debugger](https://github.com/bhatadarsh/Automated-Pipeline-Debugger) — Airflow failure intake and triage
- [NL2SQL](https://github.com/bhatadarsh/NL2SQL-Task) — natural-language analytics
- [NGINX log monitoring](https://github.com/bhatadarsh/elk-nginx-monitoring) — Filebeat to Elasticsearch to Kibana
- [Vehicle plate detection](https://github.com/bhatadarsh/Vehicle-licence-detection) — OpenCV and OCR
- [FactFuse](https://github.com/bhatadarsh/FactFuse-A-Youtube-Transcript-Summarizer) — transcript summarization and scoring

</details>
