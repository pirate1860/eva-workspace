# V0.8.2 实际基准执行报告
两项独立基准脚本退出码0，内部校验均通过。历史359项业务测试未重跑，无新增单元测试。环境spreadsheet warmup警告与EVA无关。

容量：
```json
{
  "scope": "local ASGI SQLite CAS; single run; no network",
  "platform": "Linux-6.18.64-x86_64-with-glibc2.41",
  "python": "3.13.5",
  "measurements": {
    "stage_127_mib_seconds": 1.986831111000356,
    "commit_128_mib_seconds": 0.762266849000298,
    "replay_seconds": 0.010271929000737146,
    "missing_part_recovery": true,
    "batch_bytes": 134217728,
    "export_seconds": 0.7271711099992899,
    "archive_bytes": 134222761,
    "large_physical_objects": 1,
    "export_verified": true,
    "integrity_after_transfer": true
  },
  "peak_rss_kib_linux": 414328
}

```
搜索：
```json
[
  {
    "synthetic_documents": 25,
    "matches": 5,
    "incremental_setup_seconds": 0.8975156860005882,
    "median_query_ms": 47.259934000067005,
    "samples": 5
  },
  {
    "synthetic_documents": 100,
    "matches": 20,
    "incremental_setup_seconds": 2.3172846699999354,
    "median_query_ms": 162.67405600046914,
    "samples": 5
  },
  {
    "synthetic_documents": 250,
    "matches": 50,
    "incremental_setup_seconds": 4.748986130999583,
    "median_query_ms": 371.32362099964666,
    "samples": 5
  }
]

```
