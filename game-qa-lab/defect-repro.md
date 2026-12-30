# QA 场景：重复事件导致版本统计膨胀（预防性回归用例）
**假设缺陷，不是实际生产缺陷**：客户端超时后重发同一事件，如果服务不识别重复 ID，A/B 报告可能重复计算延迟与崩溃事件。

## Steps
1. 启动全新本地数据库的 server。
2. 创建会话 `s1`（build A）。
3. POST /events 两次相同 JSON：`{"id":"e1","session_id":"s1","kind":"latency","value_ms":42}`。
4. 再用同一个 ID 修改 value_ms 为 43，POST /events。
5. GET /events?session_id=s1 和 GET /report。

## Expected vs observed
- 第一次 201；完全相同重放 200，`replayed: true`；内容冲突 409。
- 查询仅含 1 条记录，报告中 A 的事件数为 1。
- 自动化测试 `test_replay_and_conflict` 与 `test_parallel_duplicate` 实际通过。并发 4 次一个创建、三个重放。
- 假设错误影响优先级：P1（若影响真实线上发布决策）；当前仅为练习中的预防性验证，不虚称发现商用缺陷。
