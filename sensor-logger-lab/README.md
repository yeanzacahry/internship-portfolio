# Sensor Logger Lab | 传感器采样、滤波与告警验证

**AI-assisted practice / 原创学习练习**。一个可移植的 C99 传感器处理核心、CSV 回放工具与 Python HTML 报告，模拟普通民用设备的电压采集与阈值事件记录。不是课程光强测量项目的实物复刻，也不是实际工业控制或安全系统。全部输入由固定随机种子生成；未连接 ADC、MCU、示波器或真实传感器。

## 60 秒体验

1. 下载并解压本目录（或克隆作品集），进入 `sensor-logger-lab`。
2. 用 GCC 或兼容 C99 编译器和 Python 3.10+（仅标准库）。Windows 可使用 WSL 或 MSYS2 GCC，Linux/macOS 可使用 GCC/Clang。
3. 打开 [示例报告](demo-report.html)（在 GitHub 下载 HTML 后用浏览器打开），查看原始电压、过滤波形、告警区间与异常台账。

```sh
gcc -std=c99 -Wall -Wextra -Werror -pedantic sensor_core.c sensor_logger.c -o sensor_logger
./sensor_logger demo-input.csv > output.csv
python3 report.py output.csv report.html
sh verify.sh
```

`verify.sh` 在临时目录编译，检查已提交 CSV 和 HTML 的字节级确定性，并运行 26 项 C 核心检查和 8 项 Python 集成测试。也可单独执行 `python3 -m unittest test_integration -v`。

## 技术结构

| 文件 | 作用 |
| --- | --- |
| `sensor_core.h/.c` | 固定大小环形缓冲、整数 ADC 转电压、中值滤波、滑动平均、滞回、连续确认 |
| `sensor_logger.c` | 桌面 CSV 回放，严格校验输入与逐样本日志 |
| `make_demo.py` | 固定种子的 161 条合成记录，含噪声、阶跃、尖峰、非法 ADC、长间隔和重复时间戳 |
| `report.py` | 独立 HTML/SVG 报告，无第三方服务 |
| `sensor_tests.c`、`test_integration.py` | 边界、状态机、异常输入、回放一致性及报告验证 |
| `demo-input.csv`、`demo-output.csv`、`demo-report.html` | 可直接复现的模拟输入、记录与报告 |
| `test-results.txt` | 实际桌面测试结果 |

### 采样流程

```
ADC(0..4095) → mV（假设 Vref=3.3 V） → 中值3 → 平均5 → 阈值状态机 → CSV → HTML
```

- 全部整数计算，无动态分配、浮点处理或 RTOS 依赖。电压为 (ADC × 3300 + 2047) / 4095 的整数近似；真实 ADC 需参考电压与偏置校准。
- 最近三次采样取中值，抑制孤立尖峰；再对最近五次取均值，降低噪声。窗口未满时展示输出，但不进入阈值判断；滤波会带来响应延迟。
- 连续三次滤波结果达到 **2100 mV** 才告警；已经告警时，连续三次结果低于或等于 **1800 mV** 才清除。中间区域保持状态，避免频繁跳变。
- 记录非法 ADC（负值或超过 4095）、重复/逆序时戳；超过 500 ms 间隔重置滤波窗口及确认连击，但保持已有告警，直至有效低阈值确认。uint32 毫秒计数允许正常回绕（假设相邻有效时戳间隔小于 2^31 ms）。这不是经过认证的安全或故障报警逻辑。
- CSV 中无效样本保留原始时刻和输入、电压字段为空，不能当作 0 mV；报告保留异常行。

## 实际桌面验证（示例数据）

| 指标 | 结果 |
| --- | --- |
| 总记录 | 161 |
| 有效测量 | 159（158 正常、1 长间隔） |
| 拒绝记录 | 2（非法 ADC 和重复时戳） |
| 告警产生 | 4000 ms（合成时间） |
| 告警清除 | 13000 ms（合成时间） |
| 测试 | 26 项 C 检查，8 个 Python 集成测试通过 |

以上是代码实际运行结果，不是实物采样。源码及结果可以重新运行；未验证 Keil、STM32CubeIDE、ESP32/Arduino、硬件接线、定时器精度、DMA、串口吞吐或现场可靠性。移植时只需将 MCU 的采样和时基接到 `sensor_feed`，但需合适的 ADC 量程、校准、采样时钟和硬件验证；不要直接用于人身或设备安全关键场合。

## 面试准备

先自己运行、改参数、复现异常，再在简历写自己真正掌握的部分。

1. 为什么中值比均值更适合孤立尖峰？请在 1600 ms 的模拟尖峰对比 raw 与 filtered。
2. 为什么高低阈值不同？把连续确认次数从 3 改为 1，比较告警触发和抖动。
3. 采样回绕和重复时间戳如何区分？解释无符号差值与半范围约束。
4. 非法 ADC 为什么为空而不是 0？长间隔为何重置滤波而保持告警？
5. 若移植 STM32：设计 ADC 定时触发、DMA 缓冲区与 UART/CSV 发送层；说明需要验证实际参考电压、采样频率、噪声与资源占用，不声称已实现或实测。

English: portable simulated 12-bit ADC logging, median/moving-average filtering, hysteresis and consecutive-sample confirmation, deterministic fault-injection replay, and a standalone HTML report. Host-verified learning demo only; no physical measurements or production deployment.
