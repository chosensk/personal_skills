# YonBIP 采购价格调整单与计税口径

依据为 2026-12-13 富尔泰克租户的开放平台契约与两轮含税真实联调。用于缩小复核范围。跨产品、版本或账套时先验证差异。沿用主技能的在线核验要求。

## 先分清业务动作

报价审批在 OA 完成。要保留价格来源、审核与撤回记录时，按一张报价一张多行调价单处理。用友保存后由交易类型触发审核，审核后生成价格目录。以回执单号、审核详情、来源目录三处证据确认，不凭保存成功断定已生效。停用目录、弃审调价单、删除开立单各有独立作用。曾被采购订单引用的单据未做破坏性验证，不能承诺能撤回。

## 给定采购确认价，另一种价格怎么算

| 字段 | 含税报价 | 未税报价 |
|---|---|---|
| priceFlag | 1 | 0 |
| taxPriority | 0 含税优先 | 1 无税优先 |
| 明细仅传一个价格 | oriTaxUnitPrice | oriUnitPrice |

扣税类别 discountTaxType 独立于报价口径。设税率 r=13%，接口 taxRate 传 13。FETK01 普通采购两种报价均用字符串 `"0"`，以采购确认价为准，让用友按币种精度算另一价。

- 0 应税外加。税额以未税金额为基数。含税价 ÷ (1+r) 得未税价，反向乘 (1+r)。本租户税目 VATR1 实测 1 元得到 0.88496 元，历史同物料不同供应商含税 3 元对应 2.65487 元。五位小数仅为本次观察。
- 1 应税内含。税额以含税金额为基数。含税价 × (1−r) 得未税价，实测 1 元得到 0.87 元。出现此值先查扣税类别，别靠改小数位修正。
- 不能因供应商报含税就选 1。先核对业务约定、历史已审核单及税目。未税方向仅做本地用例。旧目录纠错应保留原单计税口径，禁止全局替换。
- 精度超限时查实际出站 JSON。曾同时传 1 和本地反算的 0.884956 被拒。按契约只传确认价，核对原价及税率，避免将派生价当成必须六位相等的条件。

## 官方入口

- [保存](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=4c5c54279bb3486dba2ced21eb976c13&isOrigin=1&selectApiTab=open) 核对价格字段、扣税类别和 MDD 幂等链接。
- [详情](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2417575423861325831&isOrigin=1&selectApiTab=open) 与[目录](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=f239f3a942114a4e93ef8c4fa723e4d0&isOrigin=1&selectApiTab=open)分别查单据和来源行。
- [标准审核](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=1981517324375556099&isOrigin=1&selectApiTab=open) 注意无审批流前提。审核接口无已确认的反向弃审契约。
- [增值税法实施条例第十六条](https://tianjin.chinatax.gov.cn/11200000000/0300/030004/03000418/20251231101843846.shtml) 可核对一般计税下合并定价的换算公式。

## 富尔泰克新增页和租户 API 的字段对照（2026-12-14）

选 FETK01 后打开“只看必填项”，横向滚动调价物料表至末列，再查适用组织。以下是本租户当日模板的 14 项，换租户、交易类型或模板要复查。

| 区域 | 页面必填 | 接口处理 |
| --- | --- | --- |
| 表头 5 项 | 所属组织、调价日期、交易类型、业务类型、价格标识 | `organizationCode`、`vouchdate`、`bustype_code`、`businessType`、`priceFlag`，同步核对 `taxPriority` |
| 调价物料 8 项 | 是否预估价、计价单位、无税单价、含税单价、币种、税目编码、税率、生效日期 | 每行写预估价、`productUnitCode`、确认口径单价、`currency_code`、`taxRateCode`、`taxRate`、`effectiveDate`。两价页面都带星，保存接口只需其一，另一价由用友计算 |
| 适用组织 1 项 | 组织编码 | `applicableorganization[].organizationCode` |

供应商、物料编码在 FETK 推送端另作必填。不要仅依赖页面星号生成 OpenAPI 校验。

### 预估价字段怎么找

公开保存文档未列此租户自定义项。登录本租户，进入 API 文档 → 价格调整单保存 → Body 参数 → 全部展开，按“是否预估价”查父级。在调价单列表用同名筛选项核对选项与编码，页面列名不可直接用作请求键。

每个 `adjustpricedetail[]` 元素内增加 `"AdjustPriceDetailDefineCharacter":{"tz006":"1"}`。字符串 `"1"` 为是，`"2"` 为否。勿传布尔值、表头字段、页面扁平键 `AdjustPriceDetailDefineCharacter__tz006` 或历史详情的 `item190rc`。实测以真实单号回看列值为“是”。
