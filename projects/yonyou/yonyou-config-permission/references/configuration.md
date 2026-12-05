# 用友配置与权限参考

| 场景 | 资料入口 |
| --- | --- |
| 角色数据范围、受控对象和字段标签 | [对象建模](https://community.yonyou.com/kb/detail/4?chapterId=373) · [数据权限](https://community.yonyou.com/kb/detail/4?chapterId=390) |
| 参照候选、默认值和页面生命周期 | [页面设计器](https://community.yonyou.com/kb/detail/4?chapterId=376) · [参照页面建模](https://community.yonyou.com/kb/detail/4?chapterId=377) · [生命周期和监听事件](https://community.yonyou.com/kb/detail/4?chapterId=395) |
| 流程与发布 | [YonBuilder 工作流](https://community.yonyou.com/kb/detail/4?chapterId=379) · [发布管理](https://community.yonyou.com/kb/detail/4?chapterId=383) · [U8+ V15.0 产品手册入口](https://down.iufida.com/study/manual/14155.html) |
| FETK 集成配置 | 在目标版本仓库查 OA、ERP 的配置绑定、服务 `application.yaml` 与 `docs/nacos/`。先找实际消费方，再查授权范围内的配置值和运行证据 |

## 参照与字段标签补充资料

- [ReferModel 参照模型](https://community.yonyou.com/kb/detail/4?chapterId=401)用于核对参照默认值及脚本赋值方式。
- [原厂对象扩展示例](https://community.yonyou.com/kb/detail/4?chapterId=416)用于查阅原厂扩展方式。已有原厂字段是否可加管控标签仍需核对。
- [官方字段编辑器截图](https://community.yonyou.com/shareThumbnail?fid=862980571230664)和[官方数据权限标签截图](https://community.yonyou.com/shareThumbnail?fid=862980571230665)用于定位入口，以目标租户当前界面为准。

## 脱敏案例

- **关闭价格目录同步。** 先让业务动作具体化：ERP 从用友定时拉取，还是 OA 终审后自动推送。分开检查手动入口、已入队任务及模块总开关。历史案例只证实了配置中心读取结果，进程实际生效和刷新行为仍需验证。
- **限制角色可用交易类型。** 分别验证参照候选、打开新增页时的默认值、保存和提交校验。某租户曾观察到候选被限制但新增默认值仍不符合预期。用目标角色和对照角色分别验收。若需要强制提交限制，应验证服务端校验；原厂字段能否扩展取决于产品版本与目标租户。
