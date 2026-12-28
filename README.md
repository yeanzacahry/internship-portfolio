# Internship Portfolio | AI-assisted practice projects

Four small, reproducible practice projects prepared with AI assistance for internship interview preparation. These are original learning demos, not production deployments or employer work. The API tests use a local mock and the video input is synthetic; no real platform or model performance is claimed.

## 1 · LLM API diagnostics / 大模型接口诊断

Python CLI for checking compatible chat-completion endpoints and classifying successful responses, authentication/permission failures, throttling, server errors, malformed responses and timeouts. API keys are read from the environment and not logged. The local mock needs no key.

```bash
python api_diagnostics.py --demo
# Optional: supply your own HTTPS compatible endpoint and model
python api_diagnostics.py --endpoint https://YOUR-ENDPOINT/v1/chat/completions --model YOUR-MODEL
```

See [mock scenario results](api_demo.json). The seven cases were simulated, not real provider evaluations.

## 2 · Video content analytics / 视频内容运营数据分析

Python/Pandas pipeline that validates a CSV, removes duplicate IDs and invalid rows, calculates weighted and median engagement, and produces CSV summaries, charts and an HTML report. The demo fixture has 120 valid synthetic records plus one duplicate and one invalid record; it is **not real Bilibili data**.

```bash
python -m pip install -r requirements.txt
python video_analytics.py
```

Preview of the synthetic dataset:

![Engagement analytics demo](overview.png)

## 3 · Echo Arena / 临界回响：游戏战斗与版本QA原型

Original 2D action prototype with directional strikes, attack windup and recovery, finite stamina, dash invulnerability, a two-phase boss, A/B balance presets, and local event telemetry. Download [the playable HTML](arena-duel.html) and open it locally in a browser (no installation). See [design and QA notes](ARENA_README.md), [automated simulation tests](arena-tests.cjs), and [source bundle](echo-arena-source.zip).

```sh
node --test arena-tests.cjs
```

12 automated simulation tests passed. Manual playtesting and browser/device compatibility remain unverified in the build environment. All visuals are original geometric placeholders; final role art is intentionally replaceable. No commercial game materials or real-player data are included.

## 4 · Six-digit digital clock / 六位数字电子时钟

AT89C52 embedded learning project with a 24-hour timekeeping state machine, Timer2 tick design, six-digit seven-segment multiplexing, three calibration buttons, and debouncing. Download [the interactive browser demonstration](clock-demo.html) and open it locally (no installation), read [design, pin mapping and test notes](CLOCK_README.md), or download [the firmware and tests](clock-firmware-source.zip).

```sh
gcc -std=c90 -Wall -Wextra -Werror -pedantic clock_core.c clock_tests.c -o clock_tests
./clock_tests
node clock-demo-tests.cjs
```

12 portable C checks and 8 JavaScript core checks passed. The target-specific Keil C51 compilation, Proteus simulation, physical circuit and browser compatibility remain unverified. This is an AI-assisted educational practice expansion, not a verified physical implementation.

## Reproduce the tests

```bash
python -m pip install -r requirements.txt
python -m unittest test_projects -v
```

Five tests cover the mock API scenarios and insecure credentials, missing fields, cleaning and metrics, and an end-to-end report generation. Python 3.10+.

[Download the organized source package](full-projects.zip) with module folders, fixtures, example outputs and tests.

**Interview guide:** Explain HTTP error classes and mock vs. production behavior. Explain the difference between weighted engagement and per-video median, data cleaning, sample counts, and why correlation is not causation. These are AI-assisted practice demos; reproduce and understand them before claiming skills or independent authorship.
