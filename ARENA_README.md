# Echo Arena · 临界回响 / Playtest Lab 01

在浏览器里挑战两阶段守卫，切换 A/B 版本对比闪避窗口和攻击前摇。

## 60 秒体验
1. 下载 [arena-duel.html](arena-duel.html)，直接用现代浏览器打开，无服务端、无依赖。
2. 点击开始。WASD / 方向键移动；J 攻击；K 或空格闪避；P 暂停。手机可用屏幕控件。
3. 走近守卫，读红色预警，闪避或走位，等待回复窗口反击；守卫低于一半生命进入第二阶段。
4. A/B 版本调节闪避无敌窗口及守卫前摇；每次切换重新开始。导出事件 JSON 可用于下一阶段的 QA 仪表盘。

## Implemented systems / 实现
- 60 Hz 固定步长模拟、玩家/敌人状态机、位置与边界、方向性近战判定、攻击前后摇、耐力与闪避无敌窗口。
- Boss 两阶段，第二阶段交替使用范围与直线攻击；精确区分判定命中、走位避开与无敌闪避。
- 对局事件保存在当前页面，可导出时间戳、版本参数、胜负、攻击次数、承伤和闪避统计。
- 角色用几何图形绘制。替换为 PNG 或 SVG 时，按角色中心对齐，碰撞判定仍由模拟核心计算。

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

## 战斗判定与版本对比
- 固定时间步长让判定与帧率解耦；渲染与模拟核心分离。
- 输入/前摇/后摇/无敌窗口由状态和倒计时控制，测试可在不依赖图形界面的情况下复现。
- 在相同场景下分别运行 A、B 两个版本，对比闪避次数和承伤。
- 日志分别记录攻击落空和无敌闪避，便于按时间顺序复查判定。
