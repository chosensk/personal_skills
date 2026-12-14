# YonBuilder 价格调整单弃审

2026-12-13 富尔泰克租户已验证。原厂页面服务属于版本相关实现，升级后重新核验。先定位 FETK 后端仓库 `script/yonyou/fetkPriceUnauditV1.js` 和 `YonyouBomClient.unauditAdjustment`。复用已发布脚本，勿另建重复接口。先按主技能复核官方契约及当前标准 API，不能仅凭搜索不到宣称全产品不支持。

## 调用链

- 本例标准保存、详情、审核、删除均可在授权目录检索。标准审核不能当作弃审开关。前端已授权的弃审动作提供验证线索。确需重新抓包时，只在用户授权的测试单上操作，保留方法、路径、字段类型、业务状态，不复制 Cookie、令牌或完整网络归档。
- 历史扩展为价格中心自定义 OpenAPI `/a63bo435/yonbip/PCC/fetkPriceUnauditV1`，网关前缀 `/iuap-api-gateway`。版本 V4 是历史实测值。租户前缀、模板 ID、域名和交易类型内部 ID 以当期发布脚本及界面为准。脚本入口 AbstractAPIHandler.execute(request)，入参直接取 id、code、pubts、sourceKey 四个字符串。19 位主键全程按字符串传递，校验正整数和 Long 上界，不转 JavaScript Number。单号 JGTZ 加 11–20 位数字，版本时间精确到秒，来源键为 32 位小写十六进制。
- `ObjectStore.postman(method, base + path, headers, body)` 使用平台上下文。base 取 ObjectStore.env().url 并验证固定域，调用路径固定，Content-Type 为 application/json;charset=UTF-8。兼容字符串或对象回包，禁止调用方指定 URL、动作或透传凭据。

## 原厂服务顺序

以下路径均在 `/yonbip-cpu-bcprice` 下。公共参数包括 serviceCode=ycPriceChange、terminalType=1、fromYonyou=true、sbillno=pu_adjustpricelist、businessStepCode 为空。以仓库脚本核对完整参数。

1. POST `/billmeta/actionHasDataAuth`，传 action=unaudit、billNo=pu_adjustprice、ids=[id]。要求业务码 200 且 data[id] 严格为 true。
2. GET `/report/detail`，附 billnum=pu_adjustprice、tplid、id。要求来源单号、ID、pubts、组织、交易类型、备注前缀 `[FETK01:<sourceKey>]` 全匹配，status=1、verifystate=2、isWfControlled=false。版本变化即停止，禁止拿新版本自动覆盖旧确认。
3. POST `/bill/unaudit`，cmdname=cmdUnAudit，businessActName 取“价格调整单-弃审”并编码。外层 billnum=pu_adjustprice，data 是 JSON.stringify 后的字符串，仅从已验证详情组装 id、code、pubts、organizationId、organizationCode、bustype、status、verifystate、isWfControlled、vouchdate、remark。禁止直接转发上游任意对象。
4. 脚本外层 code=200 仍须读取 data.state。INVALID 查格式，CONFIG 查环境，DENIED 查权限，MISMATCH 查版本与来源，UNKNOWN 查调用审计。ACCEPTED 只说明受理，需独立回查开立及目录清空。脚本不执行删除。

## 清理及回归

未被引用的测试单已实测无需先停用目录。用友详情回到 status=0、verifystate=0，按来源单号查目录确实为空，再核对版本后才可按明确授权单次调用标准删除。超时不重发。被订单引用、受工作流控制、非本系统来源等不得套用。回归覆盖空请求、超长 ID、不同组织、过期版本、无权限、异常回包及受理后状态不变。
