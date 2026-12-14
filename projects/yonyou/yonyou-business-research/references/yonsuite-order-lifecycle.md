# YonSuite 单据删除、关闭与打开

适用于 YonSuite，依据 2026-12-12 查阅的用友官方知识库和一次租户核查。先用本页回答同产品、同单据的标准能力问题，标明日期与边界。问当前配置、版本变化或出现相反现象时，定向核对相关入口。设计修改仍按主文件要求在线复核，优先打开下面的原文。

## 先确定业务目标

问清是删除开立单、保留历史并停止履约、限制非本人操作，还是收回所有人的删除权。分别核对单据状态、订单执行状态、行状态、是否关闭、下游引用。制单人以单据记录为准，业务员、提交人和当前登录身份可能不同。不要从“待发货”推断“开立”，也不要从“已完成”推断手工关闭。

| 销售订单需求 | 可复用结论与官方依据 |
|---|---|
| 只允许开立时删除 | 审核中、已审核不能直接删除。按流程恢复至开立后仍要检查引用和下游，开立是必要条件。见[审批与删除](https://success.yonyou.com/community/askDetail?aId=ba5a90c3abcc6e980afe93b1b999d1a677a00b851b58675d&cid=f534db71f1f5da2d&themeType=3)、[下游限制](https://success.yonyou.com/community/askDetail?aId=c901038ebac03d8d2589fd2acc7fd55979acaae441258de0&cid=f534db71f1f5da2d&themeType=3)、[开立单被引用](https://success.yonyou.com/community/askDetail?aId=3392ca32c1643605c2461234958ff827ab0bf024401bb2ec&cid=f534db71f1f5da2d&themeType=3)。调研期间禁止实际弃审、解除引用或删除。 |
| 只允许开立时关闭 | [官方明确开立态不支持关闭](https://success.yonyou.com/community/askDetail?aId=729204d8a78522fd237fefb725a3aa4c61bc3c7cf32fe6eb&cid=f534db71f1f5da2d&themeType=3)。审核后才能关闭，叠加“仅开立”校验可能使所有状态都无法关闭。若目标是留痕作废，需另查相应能力。 |
| 停止或恢复履约 | 支持整单或整行关闭、重新打开，不支持指定任意数量。关闭行不能删除，存在关闭行时弃审受限。见[关闭与打开](https://success.yonyou.com/community/askDetail?aId=da60e3d590486ce0f335228ecc94df15ddb6f26b938e3802&cid=f534db71f1f5da2d&themeType=3)、[关闭数量](https://success.yonyou.com/community/askDetail?aId=729204d8a78522fd56cd2d713b29388b0feebc132b3677a0&cid=f534db71f1f5da2d&themeType=3)、[关闭行与弃审](https://success.yonyou.com/community/askDetail?aId=fdcc3654a2ce816ae721aa8903d64d09e9c882d87beb9da2&cid=f534db71f1f5da2d&themeType=3)。 |
| 关闭需要审批 | [关闭申请生成销售订单变更单](https://success.yonyou.com/community/askDetail?aId=1dadd0e63f454c567c66b25050efc2fafdfa44d642a4a74d&cid=f534db71f1f5da2d&themeType=3)，审核后关闭。[只支持整单申请](https://success.yonyou.com/community/askDetail?aId=5b02038685615fcc0e3b27498ef54f3658a608e730feabbd&cid=f534db71f1f5da2d&themeType=3)，另查直接关闭、行关闭、批量关闭、[关闭申请权限](https://success.yonyou.com/community/askDetail?aId=3651f26f6df3be0e9c0fa8708433ad30dca85a950b759443&cid=f534db71f1f5da2d&themeType=3)和[销售管理调度任务](https://success.yonyou.com/community/askDetail?aId=b0d3d0fa15e7407948a6bfa5d6123717c5a8eca5e45497b6&cid=f534db71f1f5da2d&themeType=3)。 |

## 分清授权范围和动作条件

- 要保留查看他人单据、只允许操作本人单据，优先查动作前规则。要连本人也禁止删除，查角色功能权限中的销售订单 → 删除。两者的入口、日志和收权验证见已安装的 `yonyou-config-permission` 的 `references/yonsuite-action-permissions.md`。列表只勾一张也可能走批量动作。
- [创建者本人数据权限](https://success.yonyou.com/community/askDetail?aId=a913ba72a7775ac95419aadb6dff20adf022ae730c96c540&cid=f534db71f1f5da2d&themeType=3)可能收窄可见范围。供应链常用“身份 → 本人”，应收应付常用“用户 → 当前登录用户”，先检查受控对象及创建人参照。不要直接沿用较早的人员字段变通方案。
- 跨单据逐类查标准规则，未证实全产品统一开关。[销售报价与销售订单](https://success.yonyou.com/community/askDetail?aId=c34e026959fac15738181f3347ac3f78113db1ecc95af482&cid=f534db71f1f5da2d&themeType=3)、[请购单与采购订单](https://success.yonyou.com/community/askDetail?aId=e0730b27f1c911683e015b76d29f7eae8b16531105a822c0&cid=f534db71f1f5da2d&themeType=3)、[库存单据](https://success.yonyou.com/community/askDetail?aId=634d6344b69e35b3953aea88c28010f743cf14a6d2dd5398&cid=f534db71f1f5da2d&themeType=3)有本人操作规则案例，名称和动作范围各异。[预付单](https://success.yonyou.com/community/askDetail?aId=729204d8a78522fd980044d4e3968b665dc9370ebdce6565&cid=f534db71f1f5da2d&themeType=3)有待提交且本人删除的说明，[采购发票](https://success.yonyou.com/community/askDetail?aId=a88b50cba628d9e7a1ac7ea47495fb6a1c8db26461eb20a5&cid=f534db71f1f5da2d&themeType=3)审批中不可删除，[差旅报销单](https://success.yonyou.com/community/askDetail?aId=6dd19bec66d3c10cf74c6c446dba3719d696c801112af129&cid=f534db71f1f5da2d&themeType=3)有本人删除的交付案例。不可跨模块套用。
- 原链接失效时，到[官方社区按 YonSuite 搜索](https://fwq.yonyou.com/community/search?cid=f534db71f1f5da2d&value=销售订单关闭)，优先用实际按钮名、报错或文章标题。核对产品、官方答复和发布时间，区分产品说明与交付案例。不要因公开搜索无结果断言不支持。
