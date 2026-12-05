# FETK 用友同步排查资料

先在目标版本的项目仓库搜下列入口。文件名、日志字段及发布机制可能随版本变化，找到后再核对消费方与测试。

| 排查方向 | 资料入口 | 需要确认 |
| --- | --- | --- |
| 档案、BOM 与定时任务 | ERP 模块内的 `MaterialMasterSyncJob`、`VendorMasterSyncJob`、`BomSyncJob` | 调度入口是否创建批次，工作器是否认领，结果是否发布 |
| 物料价格、限流与存储 | `docs/yonyou-traffic-control.md`、`docs/changes/yonyou-price-sync-optimization.md`、`PriceSyncService`、`PriceSyncStore` | 价格目录和发票分开取证，检查发布指针与引用，再评估数据保留 |
| 报价写入 | OA 模块的 `QuotationPriceSyncService`、`YonyouQuotationPriceCatalogGateway`，以及 ERP 的 `ErpQuotationPriceCatalogController` | 自动与手动入口、写客户端、用友逐条回执和业务结果 |
| 上游接口 | [用友开放平台 API 文档](https://open.yonyoucloud.com/#/doc-center/docDes/api) | 先从目标版本的客户端调用定位实际接口，再核对分页、过滤、回执和权限 |

## 价格同步接口文档

- [采购发票列表](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=7f33e93a14d44dceb1af10d882b59712&isOrigin=1&selectApiTab=open)适合核对采购发票的拉取条件、分页和状态。
- [采购价格目录查询](https://open.yonyoucloud.com/#/doc-center/docDes/api?apiId=f239f3a942114a4e93ef8c4fa723e4d0&isOrigin=1&selectApiTab=open)适合核对目录拉取范围、分页和增量条件。

以目标版本客户端实际调用为准。历史资料记录的过滤条件和接口上限需要在目标租户核实。

## 脱敏案例

- **调度成功，档案没刷新。** 历史排查在 ERP 日志看到跳过原因，且没有新批次。先找入队证据。找到批次后再查工作器、同步结果和发布状态。没有证据表明开启开关后已完成同步。
- **价格批次失败，页面仍显示价格。** 历史排查出现限流和分页总数变化，页面仍可能读取先前发布的快照。比对本次批次与当前发布指针。隔离环境验证的快照处理不能证明目标租户的增量过滤行为。
- **外层返回成功，明细写入失败。** 历史回执中外层成功与明细失败同时出现。按明细和业务状态判断。部分成功、超时或结果不明时，先核对上游已有记录再评估重试。
