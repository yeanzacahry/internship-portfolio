# Internship Portfolio

This portfolio covers API diagnostics, video analytics, a browser game and an AT89C52 digital clock. Each project includes tests you can run locally.

## 1 · LLM API diagnostics / 大模型接口诊断

Python CLI for checking compatible chat-completion endpoints and classifying successful responses, authentication/permission failures, throttling, server errors, malformed responses and timeouts. API keys are read from the environment and not logged. The local mock needs no key.

```bash
python api_diagnostics.py --demo
# Optional: supply your own HTTPS compatible endpoint and model
python api_diagnostics.py --endpoint https://YOUR-ENDPOINT/v1/chat/completions --model YOUR-MODEL
```

[View the results of all seven local mock scenarios](api_demo.json).

## 2 · Video content analytics / 视频内容运营数据分析

The Python pipeline uses Pandas to clean video records and compare engagement by category and publishing hour. It exports CSV summaries, charts and an HTML report. The sample CSV contains 122 synthetic rows. Removing one duplicate and one invalid row leaves 120 videos.

```bash
python -m pip install -r requirements.txt
python video_analytics.py
```

Engagement by category and publishing hour

![Engagement analytics demo](overview.png)

## 3 · Echo Arena / 临界回响：游戏战斗与版本QA原型

Original 2D action prototype with directional strikes, attack windup and recovery, finite stamina, dash invulnerability, a two-phase boss, A/B balance presets, and local event telemetry. Download [the playable HTML](arena-duel.html) and open it locally in a browser (no installation). See [design and QA notes](ARENA_README.md), [automated simulation tests](arena-tests.cjs), and [source bundle](echo-arena-source.zip).

```sh
node --test arena-tests.cjs
```

The 12 simulation tests cover combat timing, hit detection, boss phases and event logging. Switch between presets A and B to compare dodge timing and attack windup.

## 4 · Six-digit digital clock / 六位数字电子时钟

The AT89C52 firmware uses Timer2 to keep time, scan six digits and debounce three buttons. The clock runs in 24-hour mode. Open the [browser demo](clock-demo.html) locally, see the [pin mapping and test notes](CLOCK_README.md), or download the [firmware and tests](clock-firmware-source.zip).

```sh
gcc -std=c90 -Wall -Wextra -Werror -pedantic clock_core.c clock_tests.c -o clock_tests
./clock_tests
node clock-demo-tests.cjs
```

The test suite includes 12 desktop C checks and 8 JavaScript checks for the clock logic. See the [hardware setup guide](CLOCK_README.md) for Keil C51, Proteus and board testing.

## Reproduce the tests

```bash
python -m pip install -r requirements.txt
python -m unittest test_projects -v
```

Five tests cover the mock API scenarios and insecure credentials, missing fields, cleaning and metrics, and an end-to-end report generation. Python 3.10+.

[Download the organized source package](full-projects.zip) with module folders, fixtures, example outputs and tests.


## 5 · Game QA Lab / 游戏接口自动化与 SQL 数据校验

Local synthetic game-version QA practice (AI-assisted): Python HTTP API, 18 passing automated tests, SQLite CRUD and multi-table JOIN, idempotent event replay, A/B summary and shell log triage. No real-game or player data.

- [Project and complete reproduction guide](game-qa-lab/)
- [Test results](game-qa-lab/test-results.txt) · [Synthetic A/B report](game-qa-lab/report.json) · [Defect reproduction exercise](game-qa-lab/defect-repro.md) · [Source ZIP](game-qa-lab/game-qa-lab-source.zip)

```bash
cd game-qa-lab
python -m unittest test_http -v
python sql_practice.py
```


## 6 · Sensor Logger Lab / 传感器采样、滤波与告警验证

Portable C99 processing core for simulated 12-bit ADC inputs, median-3 and moving-average-5 filters, hysteresis, timestamp validation and fault replay. Python generates a standalone HTML/SVG report. 161 synthetic records, 26 C checks and 8 Python integration tests passed; no physical hardware validation.

- [Project and reproduction guide](sensor-logger-lab/README.md) · [Demo report (download and open locally)](sensor-logger-lab/demo-report.html) · [Test results](sensor-logger-lab/test-results.txt) · [Source ZIP](sensor-logger-lab/sensor-logger-lab-source.zip)

```sh
cd sensor-logger-lab
sh verify.sh
```

## Verification directory / 项目验证索引

| Project | Run locally from repository root | Scope |
| --- | --- | --- |
| API and analytics | `python -m unittest test_projects -v` | Local mock and synthetic data |
| Echo Arena | `node --test arena-tests.cjs` | Deterministic combat simulation |
| Digital clock | `gcc -std=c90 -Wall -Wextra -Werror -pedantic clock_core.c clock_tests.c -o clock_tests && ./clock_tests`; `node clock-demo-tests.cjs` | Desktop clock logic, not physical hardware |
| Game QA Lab | `cd game-qa-lab && python -m unittest test_http -v && python sql_practice.py` | Local synthetic HTTP/SQLite |
| Sensor Logger | `cd sensor-logger-lab && sh verify.sh` | Host C/Python, synthetic ADC only |

These are AI-assisted practice projects for learning and interview preparation. Reproduce and understand the tests before describing personal skills. No employer, production or physical hardware work is implied.
