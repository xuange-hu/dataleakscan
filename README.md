# dataleakscan


[![ci](https://github.com/xuange-hu/dataleakscan/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/dataleakscan/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/dataleakscan/releases/tag/v1)

**数据集里混进了手机号、邮箱、私钥和 token 吗？dataleakscan 静态扫 JSONL 样本，把 PII 与密钥残留按字段和行号分级点名。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd dataleakscan
python -m pip install "dataleakscan @ git+https://github.com/xuange-hu/dataleakscan@v1"
python -m dataleakscan --data config/data.jsonl
python -m dataleakscan --data config/data.jsonl --format json
python -m dataleakscan --data config/data.jsonl --fail-on high
```

第一条命令输出：

```text
dataleakscan report
  scanned   : 3
  findings  : 4
  [critical] DL001 data.jsonl:2 private key material
             evidence: -----BEGIN RSA PRIVATE KEY-----
  [high    ] DL002 data.jsonl:3 API token or secret
             evidence: sk-abcdefghijklmnopqrstuvwxyz
  [medium  ] DL003 data.jsonl:3 phone number
             evidence: 13812345678
  [low     ] DL004 data.jsonl:1 email address
             evidence: alice@example.com
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| DL001 | critical | PEM private key block in a data sample |
| DL002 | high | high-entropy token or cloud key pattern |
| DL003 | medium | mobile number pattern in text |
| DL004 | low | email address in a non-contact field |

## 设计要点

- Each JSONL record is one scan unit; line numbers map directly to the source file.
- Private keys outrank tokens; tokens outrank PII, matching real incident impact.
- Matches are deduplicated per rule per line so one record does not flood the report.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：模型/训练数据成为一级供应链对象（dataproof 管血统，dataleakscan 管内容泄露），互补而非重复。

## 许可

MIT — xuange-hu
