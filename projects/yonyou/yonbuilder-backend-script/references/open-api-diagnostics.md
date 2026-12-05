# YonBuilder 开放接口调用与诊断案例

以下事实来自 2026 年 12 月官方文档核对与单个 YonSuite 租户的测试，属于排查起点；目标版本、租户、调用身份和接口契约须重新确认。

## 鉴权与边界

- [企业自建应用获取令牌](https://c4.yonyoucloud.com/iuap-ipaas-base/ucf-wh/console-fe/open-home/index.html#/doc-center/docDes/doc?code=open_jrwd&section=022c941650ae4989af7dd6ac7fd4d412)：`appKey`、毫秒 `timestamp` 按参数名排序拼接，以 `appSecret` 做 HmacSHA256，结果 Base64 后 URL 编码；新版路径含 `/base/v1/getAccessToken`。令牌放在业务接口 URL 的 `access_token` 参数并编码。以当前文档及租户域名为准。
- 样本环境编辑器提供 `HmacSHA256Base64(data, key)` 与 `ObjectStore.postmanPure(method, url, header, body)`；目标环境须核对实际函数和返回值。自建应用令牌身份、用户的页面权限、YonQL 数据可见范围和每个业务接口的授权分别验证。某账号可调用而另一账号缺少 `appKey`，只说明当时调用结果不同，不能单凭此断定角色是根因。
- 凭据、签名、令牌及完整含令牌 URL 不进入日志或诊断输出。优先使用平台受控配置；用户明确选择自行填入时，示例仅使用占位符。接口返回正文可能含敏感信息，诊断优先输出固定字段名、响应码和分类。
- 脱敏诊断匹配到的参数名只表示错误文本提及该名称，不能证明该参数就是缺失项；匹配为空也不能证明没有错误。对照官方契约与实际请求确认具体原因。

## 查询与删除的验证

- [计划订单列表查询](https://c4.yonyoucloud.com/iuap-ipaas-base/ucf-wh/console-fe/open-home/index.html#/doc-center/docDes/api?apiId=2152020559581937665&isOrigin=1&selectApiTab=open)（2026-04-17 文档）：URL 传 `access_token`；`data` 内 `pageIndex`、`pageSize`、`startDate`、`endDate` 标为必填，`orgId` 与 `orgCode` 的描述要求至少一个，`code` 为可选数组。字段标记和组合条件要一起读。日期的业务筛选口径须在租户验证。
- 一次测试中先成功获取令牌，查询返回 `403`；用户授权后返回 `400`，展开官方请求子字段后发现请求缺日期和组织。补齐后用户反馈查询 `code=200`。这些结果不单独证明各次错误根因、目标计划已在结果中，或删除接口有权限。先区分令牌成功、接口响应成功、查到预期记录三项证据。
- [计划订单删除](https://c4.yonyoucloud.com/iuap-ipaas-base/ucf-wh/console-fe/open-home/index.html#/doc-center/docDes/api?apiId=2411793693491593217&isOrigin=1&selectApiTab=open)：文档描述 `data` 数组中 `id` 与 `code` 不能同时为空；`resubmitCheckKey` 的要求见当前文档。检查逐项成功与失败，不能由请求返回 `200` 或幂等标识推断全批回滚。
- 先在指定测试单用只读查询验证令牌和请求；诊断通过删除前规则触发时，明确目标与非目标分支是抛错阻断还是正常返回继续原生删除，分别做本地和授权租户验证。之后如获真实删除授权，再限定样本并核对实际结果。用户反馈过一次固定样本联删成功，不能据此推断所有关系、角色及部分失败场景已验证。
