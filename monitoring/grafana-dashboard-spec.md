# Grafana Dashboard Specification
## RPA Portfolio Operations Dashboard

**Dashboard ID**: rpa-portfolio-ops  
**Refresh**: 30s  
**Time range default**: Last 24h

---

## Row 1: Portfolio Summary

| Panel | Type | Query | Thresholds |
|-------|------|-------|-----------|
| Portfolio Health | Stat | `min(rpa_bot_health)` | 1=green, 0=red |
| Total Runs Today | Stat | `sum(increase(rpa_bot_runs_total[24h]))` | — |
| Success Rate | Gauge | `sum(rate(rpa_bot_runs_total{outcome="success"}[1h])) / sum(rate(rpa_bot_runs_total[1h]))` | >99%=green, >95%=yellow, <95%=red |
| Active Bots | Stat | `count(rpa_bot_health == 1)` | 4=green, <4=red |

---

## Row 2: Per-Bot Status

| Panel | Type | Query |
|-------|------|-------|
| BOT-001 Last Run | Stat | `time() - rpa_bot_last_run_timestamp{bot_id="BOT-001"}` (display as duration) |
| BOT-001 Success Rate (24h) | Gauge | Per-bot success rate query |
| BOT-002 Last Run | Stat | Same pattern for BOT-002 |
| BOT-002 Success Rate | Gauge | — |
| BOT-004 Match Rate | Gauge | `rpa_recon_match_rate` — threshold: >99%=green, >95%=yellow, <95%=red |
| BOT-005 Compliant Controls | Stat | `rpa_compliance_controls_compliant` / 6 (of 6) |

---

## Row 3: Execution Trends

| Panel | Type | Query | Description |
|-------|------|-------|-------------|
| Run Duration Over Time | Time series | `histogram_quantile(0.95, rate(rpa_bot_run_duration_seconds_bucket[5m]))` by bot_id | P95 latency trend |
| Records Processed | Time series | `rate(rpa_bot_records_processed_total[5m])` by bot_id | Throughput |
| Failure Rate | Time series | `rate(rpa_bot_runs_total{outcome="failed"}[5m])` by bot_id | Failure trend |

---

## Row 4: Reconciliation Deep-Dive (BOT-004)

| Panel | Type | Query |
|-------|------|-------|
| Match Rate Trend | Time series | `rpa_recon_match_rate` |
| Cumulative Unmatched | Stat | `rpa_recon_unmatched_total` |
| ERP vs Bank Volume | Bar chart | From PostgreSQL datasource: `SELECT run_date, erp_total, bank_total FROM recon_results` |

---

## Row 5: Compliance Status (BOT-005)

| Panel | Type | Description |
|-------|------|-------------|
| Control Status Table | Table | PostgreSQL: latest compliance_results — shows each control_id, status, last_tested, owner |
| Compliance Trend | Time series | `rpa_compliance_controls_compliant` and `rpa_compliance_controls_noncompliant` over time |

---

## Alerting Annotations

All Prometheus alerts are configured to appear as vertical annotations on time series panels, allowing correlation of alert events with metric changes.
