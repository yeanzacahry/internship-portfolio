# Game QA Lab｜游戏版本接口自动化与数据一致性验证

**AI-assisted practice / AI 辅助学习项目。** 独立、可复现的本地游戏服务质量验证练习；作品不属于任何商业游戏，不访问真实玩家、外部服务、账号或数据。所有事件与数值均为**模拟样例**，仅用于验证自己的接口与数据库逻辑，不能解释为游戏真实性能结果。

## 60 秒上手

Python 3.10+，无第三方依赖、不需 API Key。两个终端进入本目录：

```bash
# Terminal 1: 仅绑定本机回环地址
python server.py --port 8765
# Terminal 2: 生成 A/B 版本模拟会话和事件，并获取报告
python client.py
python -m unittest test_http -v
python sql_practice.py
# Linux/macOS or WSL / Git Bash: 检查自己的本地日志及数据库
sh verify.sh qa-local.log qa-local.sqlite3
```

测试使用临时独立数据库、回环 HTTP、独立端口；不会修改演示数据。演示数据默认持久化在本地 `qa-local.sqlite3`，重复运行 client 不重复写入；要开始全新的实验，在服务停止后选择一个新数据库文件（如 `--db demo2.sqlite3 --log demo2.log`）。Windows 无 sh 时可先运行前四条 Python 命令。

## 架构与接口
```text
client / HTTP tests -> local HTTP server -> SQLite (builds -> sessions -> events)
                                |-> status/error log
                                |-> LEFT JOIN A/B report
```

| Method & path | Expected behavior |
|---|---|
| GET /health | 200 本地健康检查 |
| POST /sessions | 201 创建，重复同内容 200，ID 冲突 409 |
| POST /events | 201 创建；非法枚举/类型/边界值 422；孤立会话 404 |
| GET /events?session_id=sA | 查询会话事件，参数化 SQL |
| GET /report | 按版本聚合会话、事件、崩溃及平均模拟延迟；空版本仍显示 |
| DELETE /events/{id} | 200 删除；不存在 404 |

JSON 格式不合法返回 400，媒体类型不支持返回 415。相同请求重试与相同 ID 不同内容分别返回 200 和 409。SQLite 主键、外键、CHECK 及事务用于验证数据完整性，写入并发重放测试防止重复统计。数据库错误创建路径返回 503；未注入实际存储故障。

## 结果（实际运行）
- 18 项 HTTP/SQL 自动化测试通过，包含并发重复请求、参数校验、错误响应、外键限制、A/B 统计、删除及查询。
- 模拟 A：2 个事件，0 个 crash，平均模拟 latency 35 ms。
- 模拟 B：3 个事件，1 个 crash，平均模拟 latency 50 ms。
- 实际 CLI 演示并注入三个错误输入：409 ID conflict、404 unknown session、422 invalid event；Shell 汇总正确，外键检查为空。
- 单独 SQLite 内存练习验证 INSERT、SELECT、UPDATE、JOIN、DELETE。数据不等于用户真实游戏日志。

查看 [测试输出](test-results.txt)、[模拟报告](report.json)、[日志排查样例](log-triage.txt) 与 [缺陷复现记录](defect-repro.md)。

## QA 复现与面试练习
1. 用 client 的 request 函数将同一事件重复发送三次，核对状态与数据库记录数。再修改该事件 ID 对应的 value_ms，检查 409。
2. 在全新数据库运行 A/B 版本样例，解释为何 LEFT JOIN 保留没有会话的版本、COUNT(DISTINCT s.id) 避免事件造成会话重复计数。
3. 执行 `sh verify.sh`，从三种状态码找到异常请求、再查询 SQLite 外键约束；结合最小复现撰写一条缺陷报告。
4. 自己补一个异常边界用例，比如 60000 ms 应通过但 60001 应拒绝；讲出为何模拟值不是实测性能。
5. 面试问答：HTTP 400/404/409/422 有何差异？为什么相同事件重放不是新增？如何验证接口返回与数据库一致？怎样定位接口与数据层责任？

## 技术范围 / limitations
An original local game-service QA practice: Python stdlib HTTP, real loopback HTTP tests, SQLite constraints and joins, shell log triage. **Synthetic data only.** Not a production-grade service; no authentication, load/performance testing, external commercial game testing, security audit, cross-platform device validation or live game telemetry. Local browser compatibility not applicable. Use on your own machine only; do not expose this unauthenticated demo to a network.

Files: `server.py`, `client.py`, `test_http.py`, `sql_practice.py`, `verify.sh`, ``.
