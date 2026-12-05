# LRP 采购来源查询案例

以下是 2026 年 11 月某 YonSuite 租户的只读诊断结果，用于定位候选实体和设计验证。实体编码、来源字段、过滤、权限和返回完整性需要在目标租户和版本重新核对，不将样本关系当作所有单据来源的通用契约。

## 批量回调与诊断

- 工作台委外和采购页签展示计划订单。一次勾选两条删除，样本中的 `context` 为 `billnum=mr_plan_workbench_list`、`action=delete`、`fullname=mr.planworkbench.PlanOrder`、`transaction=false`。规则被调用两次，每次 `param.data` 含一条，`externalData.totalCount` 为 2。验证目标环境的批次语义和触发时机。
- 在指定测试记录上先验证查询并抛错阻断，核实未命中时宿主动作会如何继续。遵守用户限定的测试范围和脚本固定区域；明确失败、未命中与异常回调的行为，避免把只读查询误认为整次操作只读。
- 曾遇到平台静态校验禁止在循环内执行 `ObjectStore.queryByYonQL`。将每层有效 ID 收集、校验、去重后用 `in` 批量查询，调用放在循环外。对返回数组逐条核对匹配条件，记录未匹配、异常、权限和疑似截断，分页或返回上限依目标环境验证。ID 保持数字字符串，不把超出安全整数范围的数值转换后当作可信标识。

## 样本来源链

```text
委外计划 mr.planworkbench.PlanOrder.id
  → 采购计划 mr.planworkbench.PlanOrder.sourceid
  → 请购明细 pu.applyorder.ApplyOrders.sourceid
  → 采购明细 pu.purchaseorder.PurchaseOrders.sourceautoid
  → 采购表头 pu.purchaseorder.PurchaseOrders.mainid
```

样本中委外计划 `planProperty` 为 `2`，采购计划为 `1`。用委外计划的 `id` 反查采购计划的 `sourceid`，一对多应保留所有匹配。不要用委外计划自身的 `sourceid` 替代其 `id`，不同计划可能共用上游。`firstupcode` 需结合来源类型解释，样本中是销售源头单号。

请购明细的 `sourceid` 和 `sourceautoid` 在样本中均指向采购计划 ID，`mainid` 指向请购表头。采购明细的 `sourceid` 指向请购表头，`sourceautoid` 指向请购明细，`mainid` 指向采购订单表头。请购、采购实体实测使用 `ObjectStore.queryByYonQL(sql, 'upu')`，计划对象在当前域查询。按行校验采购明细的来源表头和来源行，再按订单表头 ID 去重。

依次用采购计划的 `id` 集合筛选 `pu.applyorder.ApplyOrders.sourceid in (...)`，以请购明细 `id` 集合查采购明细 `sourceautoid in (...)`，以采购明细 `mainid` 查 `pu.purchaseorder.PurchaseOrder` 表头并按 `mainid` 读取整单明细。反查时以采购明细 `sourceautoid` 匹配请购明细 `id`，同时校验采购明细 `sourceid` 等于请购明细 `mainid`，再读取请购明细的计划来源。检查来源类型与查询覆盖范围，空结果不能单独证明没有下游。

在该租户另一条样本中，按委外计划 ID 查当前计划曾返回空，之后独立诊断又查到该计划和一条 `sourceid` 指向它的采购计划；原因未确定。回调数据可作为经验证的特定场景候选，但不能证明关联查询完整或当前状态未变化。按需求分别验证根计划身份、下游可见性、共享关系和状态；不要将“没有查到”自动等同于“没有关联”。

样本中一个委外计划关联两条采购计划及两张采购订单，两张订单分别返回 13 行和 12 行，各有一行直接匹配该委外计划范围。单条明细匹配不代表整单可处理；采购订单可能汇总其他需求，需核查所有有效明细、共享需求、执行状态和权限。

## 多层计划联删案例

- 历史样本中，自制计划下有直接采购计划和一条委外计划，委外计划还有下游采购计划。用户当时明确要求按层联删采购及委外计划；请购单和采购订单不在该次删除范围内。不同任务需重新确认删除粒度及实际关系。
- 样本按每层计划 ID 匹配下一层 `sourceid` 构造关系，并在删除前校验计划属性、开立状态和 `issuedQuantity=0`。这是特定脚本的实现选择，不能证明共享关系、下游执行单据或查询完整性均已覆盖。
- 分层删除应关注外部接口再次触发规则、回调字段缺失、重复处理和部分成功；失败后核对实际已删与剩余记录。用户反馈过固定样本联删成功，不能据此推断跨角色、批次或回滚行为均已验证。

## 标准接口边界

计划订单列表接口的公开请求条件未列出按 `sourceid` 反查下游；返回来源字段不等于支持以该字段筛选。因此不能仅因开放接口成功就用它替代 YonQL 的下游关系查询。对多级联删先核实关系的完整性、共享和下游执行单据，再确定允许的粒度和失败处置。单次成功不证明其他角色、共享需求、并发或跨层事务均已验证。

开放平台文档列有采购订单整单删除、按表头和明细 ID 的行关闭及批量行关闭。行关闭会改变状态，其业务效果须确认。采购订单更新文档仅说明支持部分字段更新，不据此推断可删除明细。调用前核实当前接口版本、权限、状态条件、并发控制及部分失败行为。`context.transaction=false` 和独立开放接口调用均不足以证明跨单据原子回滚或幂等。[采购订单删除](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=5bad2575dfdc49d79a9328950ae2685d&isOrigin=1&selectApiTab=open) · [行关闭](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=1710388365534691335&isOrigin=1&selectApiTab=open) · [批量行关闭](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=1546251139413442561&isOrigin=1&selectApiTab=open) · [采购订单更新](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=1744462668969803778&isOrigin=1&selectApiTab=open)
