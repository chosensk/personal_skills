# OA 报价 → FETK01 → 价格目录

2026-12-13 富尔泰克真实联调。后端 bf127ec26、前端 4c7bec19c 可做历史定位，先确认当前分支与部署版本。有效证据可复用，权限、版本、配置及单据状态应实时复核。历史操作不授权新写入。

## 开始前先分流

- 旧 RPC save-price-catalog 直接写目录，历史纠错单独处理。新链路从 OA 财务台账或审批后开关进入 QuotationPriceSyncService → YonyouQuotationPriceCatalogGateway → `/rpc-api/erp/quotation/save-price-adjustment` → ErpQuotationPriceCatalogController → YonyouBomClient。不要用旧接口兜底。
- 核对 OA、ERP、管理前端版本及全部就绪实例。查实际 Nacos、写应用、租户、组织、开关、单位映射和限流策略。切换步骤看 `docs/changes/supplier-quotation-approval.md` 的 FETK01 段落，核对 `sql/upgrade/supplier-quotation/price-adjustment-revoke-postgresql.sql` 是否已执行。发布或回滚前先停推并排查在途，版本回退不会撤销用友数据。
- staging 曾连真实采购账套。可写联调前确认指定报价、测试价格、影响、清理授权与原目录基线。只读调研不发单。独立控制器联调与 OA 页面端到端分别报告。

## 先查保存证据

1. 以 tenant_id、oa_quotation.id/no、流程编号、推送时间交叉定位。界面流程编号、OA 内部报价号和用友实际单号是三种标识。审批通过 status=2 和 price_sync_status 独立。先查是否自动推送，避免重复点击。已撤回不改库复用。
2. 查 erp_yonyou_api_call 的路径、时间、耗时及脱敏业务字段。网关前缀 /iuap-api-gateway。POST `/yonbip/cpu/cpu-adjust/bill/apisave` 一单多行。data.code 提交 OA 内部报价号，实际保存 infos[0].id 和 code，回写 price_adjustment_id/code。来源标记由 FETK01、租户、报价 ID、内部报价号按冒号拼接后取 SHA-256 前 32 位小写十六进制。核对 resubmitCheckKey 和备注前缀，禁止自行换键绕过幂等。
3. HTTP 或外层 200 不保证业务成功。核对 count=1、sucessCount 或 successCount=1、failCount=0，两个成功计数同时出现须一致，计数按整数节点处理。失败看 messages、infos。逐行无序一一匹配物料、供应商、单位、币种、生效日、税率、确认价、扣税类别。quantityStart 的 0 和 0.0 均合法，字符串、缺失、非零需核对。价格精度/0.87 问题参见 yonyou-business-research 的价格调整单案例。单位按实际编码映射，PCS 在本租户为 12，不能猜“件”的编码。
4. MDD 文档说明网关对成功回执按键缓存约一小时，之后仍有业务层防重。曾出现外层 200、明细失败，改报文同键仍返回相同错误，缓存命中仅为推测。超时、202、100004、结果不明时先查原单及目录，不能仅靠等一小时、换键或重发解决。确认全部未写入且无在途请求才可经 OA 核对入口恢复。部分写入禁止整单重发。

## 保存成功但 UNKNOWN

- 保存返回 status=0 可正常发生。详情 `/yonbip/PCC/priceChange/detail` 按实际 ID 查。核对 id、code、组织编码、bustype 内部 ID、完整 remark 和 status。真实 OA 验收只保存一次，首次详情为 0，第二次为 1 且 verifystate=2，自动回写 SUCCESS。该证据说明存在审核时间差，不能倒推所有历史 UNKNOWN 都是延迟。
- 搜索 quotation_receipt_check、quotation_audit_check、quotation_detail_response、quotation_detail_unavailable、quotation_audit_exhausted。按单号、adjustmentId、时间及 callId 串联。PENDING_AUDIT（0 或 3）、NOT_VISIBLE、DETAIL_UNAVAILABLE 才继续轮询。立即查，然后依次等 1、2、3 秒，每轮只发一次详情，最多四轮。耗尽后保留关联进入人工核对。3 秒单轮请求超时、18 秒轮询预算不保证阻断慢响应体或审计写入。
- SOURCE_MISMATCH 查完整备注，IDENTITY_MISMATCH 查单号、组织、类型；PRICE_MISMATCH、TAX_RATE_MISMATCH、TAX_TYPE_MISMATCH、TAX_CODE_MISMATCH、QUANTITY_MISMATCH 回到保存回执逐行检查。明确不符、鉴权错误、中断均不重复写入。审核和目录都核实后才可按权限人工确认。
- 目录 `/yonbip/cpu/cpu-bi/api/apilist` 按 vpurchaseOrgId、vsrc_billcode、vaddType 查全分页。校验 vsrcBillCode、vadd_type=ysadjustprice、enable=1 及全部业务字段。历史客户端仅取首 20 行，大单需另核总数与分页。不能用同物料的其他来源替代。

## 管理员撤回和验收

系统维护 → 用友报价纠错 → 按 OA 内部完整报价号预检。核对版本与来源，确认整单范围。AdjustmentRevocationService 调用 fetkPriceUnauditV1，详情开立且目录清空后复核版本，再单次调用 `/yonbip/cpu/cpu-adjust/bill/apidelete`。详见 yonbuilder-backend-script 的价格弃审案例。删除后要求详情 _emptyResult=true 且无 ID/单号，来源目录为空，供应商物料目录回到原基线。查 oa_quotation_price_sync_review，成功为 REVOKED，保留审批历史并排除有效取价。REVOKING、REVOKE_UNKNOWN 仅做只读复核，禁止重复弃审删除。

联调新建草稿时每行需物料资料。遇“无法安全生成上传标识”先核对安全上下文并刷新重开。审批待办只能经授权按实例和任务 ID 逐项移交，核对原办理人及审计。曾因接任管理员也是发起人而由流程规则自动通过，不能当作多人手工审批验证。不得索取他人密码、改库、改全局模型或默认为可移交。

## 2026-12-14 富尔泰克实测：预估价与接口专用管控

- 后端基线 `fetk-cloud` 提交 `595e1d201`。核对当前实际运行镜像与 `ErpQuotationPriceCatalogController.toEntry`。所有含税、未税、注塑、非注塑及多行报价均按行传 `AdjustPriceDetailDefineCharacter.tz006` 字符串 `"1"`，与 OA 的估价编号或预估金额无关。历史调价单不回填。
- **接口成功但页面没显示“是”**：先查该报价的一次保存请求，确认每一行的嵌套对象、字段大小写和值类型。再按回执实际调价单号查看用友“是否预估价”列。标准回执可能不回传扩展字段，不能据此认定写入失败并重发。租户契约查法见 yonyou-business-research 的价格调整单案例。
- **“FETK01 为接口专用交易类型”**：先分清调用入口。网页手工保存被拒符合预期。若标准 OpenAPI 被拒，核对价格中心 `save#VALIDATE` 启用版本与 `extData.fromApi`，检查误启的诊断版本。勿修改单据标记冒充来源。保存结果不明时先核对详情、来源目录和审计，禁止盲重推。
- 本次 OA 审批后推送仅保存一次，预估价页面显示“是”，含税 1 元、税率 13%、未税 0.88496 元，管理员撤回后 OA 为 REVOKED。正式双控发布后另用 ERP 真实客户端验收，详情由开立转已审核，目录新增一行，弃审删除后详情空且目录回到基线。两轮证据分开记录。测试环境可连正式账套，复测须重新确认授权、唯一标记及清理范围。

## 2026-12-14 双控上线后从 OA 报价端到端复验

测试 OA 连用友正式账套，前端版本 4c7bec19c，OA/ERP 集成版本 5b4337cd5。本轮从 OA 页面发起，验证双控下 API 可正常保存。网页手工拦截沿用前轮证据。

1. **草稿附件**。直接给隐藏文件框选文件可能被忽略。先点击“上传图片或文档”建立选择上下文，再选文件。若仍显示“正在加载资料”，保存原草稿，按报价 ID 核对 oa_quotation_image 关联数。本轮从 0 变为 1，无需另建报价。
2. **审批与推送**。仅本单 5 个待办逐项移交管理员后自动通过。最后一个待办消失时 OA 仍短暂处于审批中，等待 status=2 且 price_sync_status=PENDING 再手工推送。按租户与内部报价号查 erp_yonyou_api_call，apisave 从 0 增至 1，failCount=0。用返回的用友单号关联后续证据。
3. **审核与目录**。priceChange/detail 从开立 0 转为已审核 1，明细 tz006=1，含税 1 元、未税 0.88496 元，OA 为 SUCCESS。本轮预估价依据详情回读。目录按物料检索时，目标供应商新增一行，原有其他供应商的同物料记录保留。
4. **清理验收**。系统维护预检须同时匹配内部报价号与用友单号。未先停用目录，调用 fetkPriceUnauditV1 后详情为 0，来源目录 recordCount=0，再执行一次 apidelete。删除后详情短暂仍为 0，随后 _emptyResult=true，来源目录仍为 0。遇到读延迟仅回查，不重复删除。网页重查只剩原供应商记录，OA 保留审批通过状态并显示 REVOKED。此例未验证采购订单已引用的情形。
