# 出库申请提交诊断与跨领域 YonQL

2026-12-14～15 单租户验证。入口、版本、组织、权限变动后重新取证。先读 [后端脚本入门](https://community.yonyou.com/kb/detail/4?chapterId=409)、[实体操作](https://community.yonyou.com/kb/detail/4?chapterId=410) 及[列表动作案例](https://community.yonyou.com/article/detail/9577)。

## 列表、卡片与规则链

- 提示“请到审批中心进行审核”时按时间对照请求路径、动作参数和脚本日志。现场曾见 batchDo 后出现 batchaudit，后者是审核；不能由此推断用户点错、提交一定转审核，或仅凭没有 ERROR 日志认定脚本从未进入。核对守卫是否静默返回。不要把审核动作也绑入提交诊断。
- 读得到但写不进自建实体时，先看[跨领域写入失败对照](cross-domain-write.md)。真实规则链与调度任务必须分开验，提交后还要独立回查。

- 先问操作入口、选中条数、时间及单据状态。列表勾一张后点提交，实测 billnum 为 po_picking_requisition_list、action 为 submit、data 为数组、externalData.totalCount 为 1。不能据此证明所有 batchsubmit 都会逐单调用 submit。
- 在单据设计器 → 单据属性 → 命令管理 → 动作核对 submit 和 batchsubmit 两条映射、规则链及有效脚本版本；只改卡片不代表列表命中。同名模板冲突先查应用扩展记录，勿重复扩展。变更前备份两条动作及节点顺序，必要时按原映射恢复，不覆盖其他人的规则。
- 诊断限定已授权的测试单。仅允许出库申请对应列表或详情、提交动作、唯一目标编码且回调只有一条。列表或批量缺总数、多选、编码冲突、其他交易类型、无效 JSON 都跳过。参数可能为对象、数组或 JSON 字符串；字符串预筛后仍须精确比较。多次回调不能仅靠数组长度还原整批。
- 测试时 transaction=false，回调与库中均曾见 status=3、verifystate=1。只记观测值，结合当前状态字典和提交后重新查询判定。报错不证明原单回滚。平台版本号和诊断输出版本号可能不同。

## 轻量回调补数

列表有 transTypeId 但缺少明细和人员信息。先按字符串 ID 和单号唯一匹配 st.pickingrequisition.PickingRequisition；仅用已校验的固定格式值，避免直接拼入任意输入。取 申请人、部门、status、verifystate，通过 `(select code from transTypeId) as tradetype` 核实 FA008，不用内部 ID 代替业务编码。

按元数据确认的表头关联字段 查询 st.pickingrequisition.PickingRequisitionDetail。先计数、再读明细，检查总数、归属、重复行及分页完整性。此租户 t023 为未税金额，t025 和 budgetMoney 在测试中为空；复核元数据后按十进制精度累计，不混用口径。长 ID 全程保留字符串。

## 跨应用对照

本案例自建配置实体的 URI 从设计器复制，不是显示名。只对虚拟记录按固定 configCode 过滤，分别投影 id、id 加 configCode、再加 testSecret。保持过滤条件不变，比较 ObjectStore.queryByYonQL(sql) 与 ObjectStore.queryByYonQL(sql, 'developplatform')。即使只投影 id，过滤仍依赖 configCode。

默认领域三次均异常，脱敏分类为 entity；显式领域三次均命中唯一行，虚拟值校验通过。domainKey 是路由参数而非授权凭证。区分异常、零行、多行、字段空和不匹配；不回显密钥、异常原文或完整上下文。同步调用集成流时先用“远程调用 → 友企联接口调用 → 选择API”生成当前租户模板，再按网关监控核实授权。

收尾：优先停用专用绑定。若版本页只有保存并启用，获准后保留原版本，用同一 execute 签名直接 return 的空操作替换诊断；回读生效版本，验证不查询、不外呼、不抛错。此举不等于解绑或恢复命令链。

## FA008 后续实测（2026-12-16 至 18 日）

先看 yonyou-business-research 的 references/scrap-approval.md 判定单据是否受控。以下为 FETK 单租户经验，历史序号只用于定位，不硬套。每轮重新记录原规则 ID、顺序、配置与脚本原文。

### 提交失败但 OA 已有实例

- 官方后端脚本入门见 https://community.yonyou.com/kb/detail/4?chapterId=409 。原会话实测后端前置 return false 未阻止原生流程，明确抛错可以阻断。原生 submitBillRule 顺序 40 曾先于 2002 扩展报未找到启用流程。临时前置顺序 1 命中，仅处理目标单，其他单原样通过。不要覆盖整个原厂规则。
- 前端 beforeSubmit、beforeBatchsubmit 同步返回 false 可截住原请求。命中后仅发一次局部 DynamicProxy 请求，按请求、单号、内部 ID、入口、响应结构核对。切单、刷新重新计算，失配不展示前一单结果。不全局替换 XHR 或消息函数。
- 详情 /bill/submit 曾返回 999 和 message。列表 /bill/batchsubmit 顶层 200 仍可能 failCount=1，检查 data.failInfos 唯一行的 id、code 和 message。测试协议仅精确识别 P05_CREATED_<实例UUID>_<入口> 或 P05_REPEAT_<实例UUID>_<入口>。分别提示已受理、已在审批。CLOSED 明确拒绝，超时、结构异常、编码冲突先查实例。不能按包含 P05 或操作成功就报成功。
- 0133 正式 PC 详情和列表临时扩展均实测自动加载、首次及重复提交。脚本管理单一路径受阻不代表模板扩展不可用。一次性控制台注入刷新会丢失。停流后原详情提交按钮曾消失。按钮显隐、监听模拟、真实发起分别取证。多选或跨类型组合 18/18 仅为前端模拟拦截，单选非目标有备用保护，不能据此认定批量后端安全。

### 保存字段未生效

0167 增量保存未携带完整单号。普通赋值及返回 param 未写入备注，规则对象 set 在顺序 1、29 能写备注，布尔或字符串 false 均未解除 isWfControlled。0168 在 stSaveBillAfterRule 35 后加同步 36，诊断异常证明对象内已改变，正常保存后备注改值和受控改值均未持久化。判断标准为重新查列表、重开详情及获准的审核动作，单看脚本内值无效。未获新持久化契约前不重试相同变体。

### 人工抢审与凭证

1. 先选有审核权、开立 0/0、isWfControlled=false 的专用副本。查列表 batchaudit、audit 和详情 audit 实际命中，记录 action，不能从按钮名推导。仅限测试 ID、单号、版本和交易类型。未知结果拒绝，切勿放宽至所有单据。
2. 0001 实测未提交详情一次 NOT_STARTED，一级待审列表及详情、二级待审详情及列表、三级待审列表共五次 PENDING。每次 0/0、版本不变，签发前自动审核次数零。全部通过后同一规则查到 APPROVED，系统审核一次，列表和详情均 1/2。该轮依赖隔离服务核对真实实例、通过状态、无待办、签发和认领。不证明用友独立验签或只有系统身份可调用。
3. 独立试验中 save#VALIDATE 拦手改但后端仍可写审批实体。不能信任可改的批准标志。0133 无签名、错签拒绝，正签放行，绑定版本后弃审使旧凭证在详情和列表单选失效。下一步查认领后人工并发、旧凭证 OpenAPI 重放、同秒改单、多选混选和移动端。不要拿模拟拒绝代替真实原单回读。
