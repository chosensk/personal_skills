# YonBuilder 后端脚本参考

以下入口来自用友开发者社区的低代码开发及 YonQL 文档索引。部分页面可能需要账号登录。实现前确认目标产品、租户、版本及权限。

| 场景 | 官方资料 |
| --- | --- |
| 选择后端规则链或 API 脚本，核对脚手架、参数、调试与异常 | [后端脚本入门](https://community.yonyou.com/kb/detail/4?chapterId=409) |
| 查实体、字段及查询能力 | [实体操作](https://community.yonyou.com/kb/detail/4?chapterId=410) · [YonQL 使用指南](https://community.yonyou.com/article/detail/10046) |
| 查函数调用、外部接口、调度和事件 | [后端脚本进阶](https://community.yonyou.com/kb/detail/4?chapterId=411) |
| 核对受支持的外部接口及权限 | [用友开放平台 API 文档](https://open.yonyoucloud.com/#/doc-center/docDes/api) |

## 补充官方资料

- [后端脚本总览](https://community.yonyou.com/kb/detail/4?chapterId=408)、[MDF 前端脚本](https://community.yonyou.com/kb/detail/4?chapterId=393)用于核对前端事件与后端规则各自的扩展入口。
- [原厂对象扩展示例](https://community.yonyou.com/kb/detail/4?chapterId=416)用于了解平台扩展方式。示例中的能力需按目标原厂对象与租户权限复核。
- [开放平台获取 access_token](https://open.yonyoucloud.com/iuap-ipaas-base/ucf-wh/console-fe/open-home/index.html#doc-center/docDes/doc?code=open_jrwd&section=022c941650ae4989af7dd6ac7fd4d412&from=openplatform)用于核对接口认证流程和凭据有效期。

## 脱敏案例

- **批量审核。** 历史样本中，一个页面请求包含 A、B 两张单据，规则每次只收到当前单据。不能靠当前行或总数反推完整选择集。需要整批判断时，请用友确认拆分前扩展点或完整批次输入，验证批次内与批次外两类样本。
- **LRP 工作台删除。** 历史样本中勾选两条产生两次回调，回调各有一行，附带相同的选择总数。诊断脚本的本地测试和宿主原生动作的实测是两种证据。用授权沙箱的专用测试单验证正常返回和抛错分别产生的效果，特别是未命中诊断条件时是否继续执行原动作。
- **测试夹具。** 用虚构记录 A/B 模拟单行与多行，另外覆盖空数据、非目标动作、长度超过安全整数的字符串 ID、查询失败和意外空结果。只有平台实测才能确认实际回调形状、权限与事务。
- **查询空结果。** 一个 LRP 样本在上游删除触发的下游回调中，按当前计划 ID 和单号查到空数组；随后独立诊断同一 ID 又查到计划及其下游，原因未确认。区分当前计划查空与下游查空，核对调用阶段、事务、权限及记录实际存在性；空数组本身不能证明没有关联。用户要求无下游时跳过的特定规则，不等于许可忽略查询异常或在其他业务中放宽完整性要求。
- **递归与部分失败。** 删除接口可能再次触发下游规则；检查回调字段是否完整、是否重复处理及各层调用顺序。记录已确认成功、失败和结果未知的单据；外层抛错或 `transaction=false` 不能证明此前外部调用已回滚。对用户说明正常返回会否继续原生操作，并在授权测试环境核实。
