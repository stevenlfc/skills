---
name: question-formulation
description: 旧版 QFT 显式调用的兼容入口。提问辅助现由 problem-driven-learning 提供，使用新入口进入统一的三阶段流程。
metadata:
  version: "1.3.0"
---

# QFT 旧入口

收到显式调用时，加载同级 problem-driven-learning 技能目录下的 SKILL.md，并使用其中的 QFT 提问辅助流程。根据当前安装位置解析相邻目录；在当前主机也可以从技能清单定位 problem-driven-learning。先交问题草案，用户确认后再生成对应的解释或结果。
