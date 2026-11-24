---
name: iot-pet-event-diagnosis
description: 排查 Chookoo IoT-Admin-Cloud 的猫砂盆宠物事件归属和可见性，包括如厕记录缺失或重复、体重订正、设备分享和统计差异。
---

# IoT 宠物事件归属与可见性排查

先读目标项目的 `AGENTS.md` 和 `project-guide.md`。确认环境、运行版本、设备型号、事件或业务标识、用户访问关系、宠物、租户和时区。在授权范围内获取最小只读证据，保护账号、设备和宠物信息。

1. 从原始设备事件定位去重键、发生和接收时间、统计日期、事件类型、删除及订正状态。核对同一事件的派生记录，比较明细与统计的读取范围，检查是否在多个入口或重试时被重复计入。
2. 核对事件的设备绑定周期、宠物归属和访问主体。区分当前主人、历史主人、家庭成员和直接设备分享。沿分享的接受、撤销及设备重绑确认访问范围，核实缺失绑定版本和跨租户记录如何处理。分别核对如厕、健康字段、云存和写操作的授权。
3. 排查体重订正、删除或重新分配时，核对待确认状态、数据库提交或回滚、Redis 变化及失败补偿。用相同事件核对入库、归属、访问过滤、组装和统计，定位首个出现偏差的环节。

从 `DeviceEventAccessServiceImpl`、`DeviceEventHistoryQueryService`、`DeviceEventQueryAppServiceImpl`、`DeviceEventStatServiceImpl` 和 `DeviceEventMutationAppServiceImpl` 定位源码。直接分享的场景可对照项目内 `doc/dev/catlitter-direct-share-toilet-events.md`，以运行版本对应源码为准。

按风险选择同租户不同绑定周期、接受与撤销分享、单次与重复事件、提交与回滚等对照样本。结论分别注明代码或测试证据、运行环境观察、真实账号与设备联调的覆盖范围。
