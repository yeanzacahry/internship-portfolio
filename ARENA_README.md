# Echo Arena · 临界回响 / Playtest Lab 01
An original **AI-assisted practice prototype** for game-development, QA and version-operations interview preparation, not an employer or shipped game project.

## 60 秒体验
1. 下载 [arena-duel.html](arena-duel.html)，直接用现代浏览器打开，无服务端、无依赖。
2. 点击开始。WASD / 方向键移动；J 攻击；K 或空格闪避；P 暂停。手机可用屏幕控件。
3. 走近守卫，读红色预警，闪避或走位，等待回复窗口反击；守卫低于一半生命进入第二阶段。
4. A/B 版本调节闪避无敌窗口及守卫前摇；每次切换重新开始。导出事件 JSON 可用于下一阶段的 QA 仪表盘。

## Implemented systems / 实现
- 60 Hz 固定步长模拟、玩家/敌人状态机、位置与边界、方向性近战判定、攻击前后摇、耐力与闪避无敌窗口。
- Boss 两阶段，第二阶段交替使用范围与直线攻击；精确区分判定命中、走位避开与无敌闪避。
- 本地真实原型对局事件、时戳、版本参数、胜负、攻击次数、承伤和闪避统计；不连接任何商业游戏或上传数据。
- 可替换角色渲染层：目前用原创新抽象几何占位，不含官方素材。后续可由用户提供可公开授权的原创角色立绘/精灵帧。素材建议透明 PNG / SVG、角色绘制中心对齐、方向/动作由渲染适配层映射；游戏判定仍按核心碰撞体计算。

## QA and reproducibility
Node.js 18+:
```sh
node --test arena-tests.cjs
```
12 deterministic automated unit tests cover configuration, movement limits, hit/miss, attack recovery, stamina, invulnerability, ring/line hitboxes, phase transition, win/defeat, event isolation and invalid step sizes. Both embedded JS scripts parse successfully. Optional local browser smoke test (Python Playwright and Chromium):
```sh
python -m pip install playwright
python -m playwright install chromium
python smoke_test.py
```
The cloud build environment had a Chromium launcher but no browser binary, so browser smoke validation was not run there. The programmatic simulation tests passed; manual browser playtest and device compatibility are still needed. No real-player analytics or production performance claims.

## 面试可复述的设计取舍
- 固定时间步长让判定与帧率解耦；渲染与模拟核心分离。
- 输入/前摇/后摇/无敌窗口由状态和倒计时控制，测试可在不依赖图形界面的情况下复现。
- A/B 参数是设计假设，不代表真的更留存。需要让玩家真实试玩、收集授权反馈、比较同样的测试场景，避免样本偏差。
- 解释为何明确区分攻击落空和无敌闪避，如何把一个可重复的事件序列附到缺陷记录里。
下一阶段：用导出的日志搭版本对比及缺陷看板，补充人工测试记录与可替换角色资源。
