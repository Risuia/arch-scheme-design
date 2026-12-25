# WorkBuddy / Codex · 建筑方案共享入口

本地执行与审核先读 [WORKFLOW.md](reuse-lab/WORKFLOW.md)。在 reuse-lab 内跑 python check_flow.py，按证据编号审核。现支持资料检索、旧版停车角点去重与轴对齐矩形间距检查。
> [跨项目复用入口](reuse-lab/README.md) · 新开发、换模型或重复报错时，先在 reuse-lab 目录运行 `python reuse.py find "任务关键词"`，查已有工具和失败样本。先复跑最小用例，只开发剩余缺口。用 `learn` 保存可复现经验，保留本项目原有设计与审查要求。
在 Risuia/arch-scheme-design 的 main 分支工作。记录实际读取的提交号和输入版本。
1. 先读 [SKILL.md](SKILL.md) 和 [口径约定](docs/00-口径契约与状态约定.md)，再查 [R16.2 研究与验收](research/WorkBuddy-R16.md) 与 [历史研究索引](research/README.md)。
2. 当前模型即可执行。优先读取已有方案和真实项目资料，区分历史证据与本次运行。无需等待第二模型，禁止代填回读。
3. 找出首个影响设计判断的差异，记录原件依据、修改前后、未通过项。用副本复验，遵守主库交付标准。输入、凭据与未授权工程文件保留本地。


## 参考图复刻与平面校核
[本地技能包](skills/facade-trace.zip) 解压后读 SKILL.md。原图描摹与项目适配分别保存。按各层平面提取洞口、墙柱、轴网，剖面核标高，由代理整理输入。先跑包内合成测试，再处理真实项目。未标定时仅输出像素稿，禁止将描摹稿当作已匹配平面的设计稿。


## 立面参考风格适配 · 优先入口
[facade-style 本地技能](skills/facade-style.zip) 包含上版描摹、纯平面投影、构件规则与分色采样、OBJ及DXF。先读 SKILL.md，运行 smoke.py。三组合成示例已标注，真实参考需逐图建立规则，单视图进深仅作假设。遇到不匹配的网格需分区，禁止直接换色冒充复刻。

包内 PRINCIPLES.md 收录构件排布、真实案例、材料尺寸来源。scripts/finish.py 按毫米重复纹理并输出构件尺寸表。仅作材质与尺度示意。

## 真实照片试验
上述包现含 PHOTO.md、observe.py 与 photo_test.py。先独立检测规则立面片段，再比对平面。实际 OpenCV 样本有明显比例冲突，只能输出待核规则。禁止从阴影直接指定材料及尺寸。

## 新版照片分割和跨数调整
[技能包](skills/facade-style.zip) 内先读 VISION.md。锁定权重、离线运行。20张窗区近似评测及两组规则段适配。不能把局部分割当作完整复刻。未附模型权重和照片。
