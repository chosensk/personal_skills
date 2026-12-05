# 用友业务调研资料

| 产品或方向 | 入口 | 用途 |
| --- | --- | --- |
| U8+ | [U8+ V15.0 产品手册入口](https://down.iufida.com/study/manual/14155.html) | 以实际版本、模块和账套选对应手册。此链接仅作为 V15.0 入口 |
| YonSuite／YonBIP 集成 | [用友开放平台 API 文档](https://open.yonyoucloud.com/#/doc-center/docDes/api) | 按产品和单据核对 API 的请求、返回、授权及操作粒度 |
| YonBuilder | [低代码开发](https://community.yonyou.com/kb/detail/4) · [对象建模](https://community.yonyou.com/kb/detail/4?chapterId=373) · [工作流](https://community.yonyou.com/kb/detail/4?chapterId=379) · [业务流](https://community.yonyou.com/kb/detail/4?chapterId=380) | 评估对象、动作、流程和扩展点，按版本及租户复核 |

## 历史调研引用的官方 API 文档

| 业务对象 | 文档 |
| --- | --- |
| 供应商档案 | [供应商档案批量详情查询 V2（listV3）](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2151560680253685764&isOrigin=1&selectApiTab=open)；业务信息为组织级子表，按问题展开请求及返回字段 |
| LRP 计划与供需 | [计划订单列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2152020559581937665&isOrigin=1&selectApiTab=open) · [供需数据查询](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2424385944911085576&isOrigin=1&selectApiTab=open) · [计划订单删除](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2411793693491593217&isOrigin=1&selectApiTab=open) |
| 请购单 | [列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=0f1453d26e6741faa95ace9533a61683&isOrigin=1&selectApiTab=open) · [详情](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=3ba66fc23dc14ff8bcb9d49900e2dfcf&isOrigin=1&selectApiTab=open) · [删除](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=e9d26fced0794701a7f19268a2b1d42f&isOrigin=1&selectApiTab=open) |
| 采购订单 | [列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=b20cfa042e5848309e96c689158c17d1&isOrigin=1&selectApiTab=open) · [详情](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=0a56a97d16244708881f22381a8a1b69&isOrigin=1&selectApiTab=open) · [删除](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=5bad2575dfdc49d79a9328950ae2685d&isOrigin=1&selectApiTab=open) |
| 委外申请单 | [列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=4474f0703e674ba3b3325f7133e4f990&isOrigin=1&selectApiTab=open) · [详情](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=596d13d2a9dd4310a0e4b6928bf1f98a&isOrigin=1&selectApiTab=open) |
| 委外订单 | [列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=21e0f5ca26724acf810ff6323980e234&isOrigin=1&selectApiTab=open) · [详情](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=3435427cca9240eab9f84bc6a7d0efca&isOrigin=1&selectApiTab=open) · [批量删除](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=2fed8ff346d14a3aa72638658f96a656&isOrigin=1&selectApiTab=open) |
| 调研中对比的查询能力 | [自定义分页查询](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=084bbee74062443ba3974bfb0a4241eb&isOrigin=1&selectApiTab=open) · [母件结构查询](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=1628124760967741448&isOrigin=1&selectApiTab=open) |

使用查询文档时，分别核对来源字段、筛选条件和分页。删除链接用于查阅粒度、前置校验和失败语义，实际操作按目标环境授权执行。调研记录未确认所有接口在目标租户均可调用。

## U8 第三方补充资料

以下教程来自历史聊天，仅供熟悉界面和配置思路。菜单、账套权限及审批行为以实际版本和官方手册为准。

- [U8 新建工作流教程](https://zhuanlan.zhihu.com/p/469075385)
- [U8 审批流配置资料](https://www.book118.com/html/2025/0103/7010010063010016.shtm)
- [U8 操作员权限设置教程](https://jingyan.baidu.com/article/f3ad7d0fe0390e0c3345bf1.html)

## 脱敏案例：LRP 委外计划与采购单据

历史租户样本观察到采购计划可用来源键指向委外计划，并可能一对多。该观察只支持计划间的一段关系。请购单与采购订单需要继续追溯明细来源，用已知关系和无关来源分别验证查询，并检查全部分页、组织权限和共享行。

调研时分别核查计划列表、请购单和采购订单详情。页面能展示字段、详情会返回字段、列表接受该字段过滤，是三件事。历史记录未证明公开接口能完整走通来源链，也未证明工作台原生入口可以替换动作并保留原计划，或独立写请求支持统一回滚。仅有这些证据时，可以给出只读查证方案和向用友确认的问题，自动联动方案仍待验证。
