# 价格调整单保存前校验与调用来源

2026-12-14 富尔泰克 YonBuilder 正式租户实测。源文件基线为 `fetk-cloud` 提交 `595e1d201` 下的 `script/yonyou/fetkPriceTypeValidate.js` 和 `fetkPriceTypeFilter.js`。复用前核对当前模板、交易类型 ID、插件和版本。下述版本号是验收记录，不表示一直生效。

## 先确认挂载位置

价格中心（ycPriceCenter）→ 数据建模 → 切换领域到 `yuncai-upu-service` → 价格调整单（`pu_adjustprice`）→ 插件管理 → 扩展点管理。业务动作列表为空也要查看这里。检查系统级扩展点 `yuncai-upu-service.pu_adjustprice#save#VALIDATE`（动作前校验，IActionValidatePlugin）。`add`、`save#POST` 不是本次校验入口。

先看“扩展插件”是否已有绑定，避免新增重复插件。本次正式版本为 `fetkValidate261214k` V5。首次建立时选择保存（save）与 VALIDATE 后才出现“脚本”选项。若普通后端函数不在候选中，从插件内“新增脚本 → 保存并调试”生成专用模板。该操作可能直接让插件行变为启用，须先获授权并准备停用路径。独立的 `fetkCtxDiag261214a` V1 当时未绑定，不是正式管控脚本。

## 已验证的参数和判断

签名为 `validate(context, diffBillVO, newBillVO, oldBillVO, extData)`。设计器只粘贴仓库文件内的 validate 方法，不带文件外层对象包装。普通后端脚本 `execute(context,param)` 不能直接套用。参见[官方后端脚本入门](https://community.yonyou.com/kb/detail/4?chapterId=409)，本扩展点以租户实际生成模板为准。

| 同版诊断探针 | 网页手工新增 | FETK 标准 OpenAPI 新增 |
| --- | --- | --- |
| extData.fromApi | false | true |
| newBillVO[0].bopenapi | 未读到 | true |
| newBillVO[0].bustype | 有值 | 有值 |
| 保存前抛错 | 已拦截 | 已拦截 |

- 探针将布尔值和同内容的字符串合并显示。正式判断只放行 `api === true || api === 'true'`，避免字符串 `'false'` 被当成真。来源只读取 `extData.fromApi`。未确认特定应用身份，不能拿单据自填 bopenapi、备注或制单人作为鉴权依据。
- 表头位于 `newBillVO[0]`。正式校验遍历 newBillVO 与 diffBillVO，兼容单对象。逐行匹配 FETK01 编码或租户内 bustype 字符串 ID。不得把 19 位 ID 转 Number，跨租户和重建档案时须重新核对。非 API 命中时抛出明确的业务错误，其余返回空对象。原厂保存会自动审核，不能只在提交前或保存后做校验。
- V4 是曾用于验证的阻断探针，不宜作为生产回退版本。版本保存启用后，还要回到插件列表确认该行实际启用。前端路径和回退见 yonyou-config-permission 的 `references/fetk01-audit.md`。

## 复测时避免误判

1. 先查同供应商、物料、组织的目录基线。只有获授权才做真实写入。首轮仅匹配顶层备注，网页测试单实际落单且自动审核。没有拦截不能推断插件未触发。诊断先核对数组层级，只对唯一测试标记返回字段存在性及布尔分类，不记录完整上下文、应用密钥、用户 ID 或请求正文。
2. 先保留已选 FETK01 的网页新增页，再启用后端并按授权验证保存被拒。前端发布后另开新页检查 A80、弹窗与直接输入。用标准 API 单次新增，实际验证 V5 放行，开立转已审核，目录新增一行。网页预分配号可能被后续 API 复用，不能凭单号判断网页落单。
3. 清理仅限授权测试单，先核对来源标记、ID、组织、交易类型、状态及目录归属。按[弃审案例](price-unaudit.md)处理，删除后复查详情空和目录恢复。诊断拦截曾使本地返回 UNKNOWN，先查真实落单结果再判断，不能盲重发。禁止把临时脚本、正式校验和正式弃审 API 一并停用。
