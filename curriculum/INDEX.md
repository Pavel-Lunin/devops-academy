# Индекс программы

Статус: **черновик программы, структурно проверяется отдельно**. Зарегистрировано 17 модулей, 28 разделов, 135 микрозанятий, 45 плановых lab-блоков. Шесть уроков S01–S02 Networking и две офлайн-labs W03–W04 подготовлены и проверены в пределах синтетической модели; остальные уроки/labs — **запланировано**.

Визуальный обзор тем, этапов и связей с практикой: [траектория DevOps в HTML](../DEVOPS-ROADMAP.html). Подробная последовательность тем, уровни обязательности и вопросы для самопроверки: [полная траектория обучения](../DEVOPS-LEARNING-PATH.html).

| Модуль / syllabus | Недели | Глубина | Входной prerequisite | Новая Т, ч | Интервью, ч | Lab, ч | Диагностика, ч | Всего, ч |
|---|---|---|---|---|---|---|---|---|
| [A-M01 — Linux CLI и безопасная лаборатория](A-M01-linux-start/SYLLABUS.md) | 1–2 | J0 | входной профиль | 6 | 2 | 6 | 2 | 16 |
| [A-M02 — Сети и безопасность соединений с нуля](A-M02-networking/SYLLABUS.md) | 3–6 | J0 | A-M01-S01-L06 | 12 | 4 | 12 | 4 | 32 |
| [A-M03 — Linux administration, Bash и диагностика](A-M03-linux-admin/SYLLABUS.md) | 7–11 | J0/J1 | A-M02-S04-L03 | 15 | 5 | 15 | 5 | 40 |
| [A-M04 — Эксплуатация TS API, Docker и PostgreSQL](A-M04-containers-app/SYLLABUS.md) | 12–14 | J0/J1 | A-M03-S03-L03 | 9 | 3 | 9 | 3 | 24 |
| [A-M05 — Monitoring I: метрики, логи и сигналы](A-M05-monitoring/SYLLABUS.md) | 15–16 | J0 | A-M04-S02-L03 | 6 | 2 | 6 | 2 | 16 |
| [A-M06 — Jenkins CI/CD и безопасная доставка](A-M06-cicd/SYLLABUS.md) | 17–20 | J0/J1 | A-M05-S01-L06 | 12 | 4 | 12 | 4 | 32 |
| [A-M07 — Ansible и небольшая автоматизация Python](A-M07-automation/SYLLABUS.md) | 21–23 | J0/J1 | A-M06-S02-L06 | 9 | 3 | 9 | 3 | 24 |
| [A-M08 — Kubernetes fundamentals и troubleshooting](A-M08-kubernetes/SYLLABUS.md) | 24–27 | J0/J1 | A-M07-S02-L03 | 12 | 4 | 12 | 4 | 32 |
| [A-M09 — Cloud/IaC и Terraform intro без расходов](A-M09-cloud-iac/SYLLABUS.md) | 28–29 | J1 | A-M08-S02-L06 | 6 | 2 | 6 | 2 | 16 |
| [A-M10 — Junior capstone и пробное интервью](A-M10-junior-capstone/SYLLABUS.md) | 30–30 | J0 | A-M09-S01-L06 | 3 | 1 | 3 | 1 | 8 |
| [B-M01 — Kubernetes глубже и Helm](B-M01-kubernetes-helm/SYLLABUS.md) | 31–33 | M | A-M10-S01-L03 | 9 | 3 | 9 | 3 | 24 |
| [B-M02 — GitOps / Argo CD](B-M02-gitops/SYLLABUS.md) | 34–35 | M | B-M01-S02-L03 | 6 | 2 | 6 | 2 | 16 |
| [B-M03 — Terraform, state, IAM и границы Cloud](B-M03-terraform/SYLLABUS.md) | 36–38 | M | B-M02-S01-L06 | 9 | 3 | 9 | 3 | 24 |
| [B-M04 — Vault, секреты и supply chain](B-M04-secrets-supply-chain/SYLLABUS.md) | 39–40 | M | B-M03-S02-L03 | 6 | 2 | 6 | 2 | 16 |
| [B-M05 — Observability II и reliability](B-M05-observability/SYLLABUS.md) | 41–42 | M | B-M04-S01-L06 | 6 | 2 | 6 | 2 | 16 |
| [B-M06 — Интеграция, backup/restore и инциденты](B-M06-integration-incidents/SYLLABUS.md) | 43–44 | M | B-M05-S01-L06 | 6 | 2 | 6 | 2 | 16 |
| [B-M07 — Platform Engineering и план рабочего опыта](B-M07-platform-next/SYLLABUS.md) | 45–45 | M/J1 | B-M06-S01-L06 | 3 | 1 | 3 | 1 | 8 |

A: 240 ч; B: 120 ч; всего 360 ч. Каждый из 45 недельных блоков: 3 + 1 + 3 + 1 = 8 ч. Подробная недельная сетка и правила резервов — в [бюджете](../docs/time-budget.md).

## Состав syllabus

Каждый syllabus содержит разделы, 60-минутные темы с понятиями и уровнем глубины, prerequisites, вопросы и источники, лабораторные блоки с контрольными точками, артефактами, негативными сценариями и критериями, а также план интервью и экзамена. Диагностика и заметки учтены в недельном времени.

Ссылки на темы программы ведут к записям syllabus. Связи prerequisites задают последовательность зависимостей модулей и тем.

Отдельный личный трек NET-01…NET-20 и его фактический статус: [NET-ROADMAP v2.0](01-networking/README.md) · [PROGRESS](../PROGRESS.md); его прохождение не засчитывает формальные критерии A-M02. Подготовленные материалы: [шесть уроков Networking](A-M02-networking/SYLLABUS.md#a-m02-s01), [две офлайн-модели labs](../labs/README.md), [банки интервью и восемь подробных примеров](../interviews/README.md). A-M02 зависит от A-M01; полнотекстовых уроков A-M01 и проверенной Linux-среды пока нет.

Навигация: [ROADMAP](../ROADMAP.md) · [PROGRESS](../PROGRESS.md) · [аудит программы](../docs/curriculum-review.md) · [глубина программы](../docs/learning-scope.md) · [бюджет времени](../docs/time-budget.md).
