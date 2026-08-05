---
id: __REDACTED__
revision: 1
created_at: "__REDACTED__"
updated_at: "__REDACTED__"
name: easyeda-api-workflow
title: EasyEDA API 使用与硬件设计工作流
description: 通过 EasyEDA API 安全执行原理图、PCB、ERC/DRC、保存和证据留存的标准流程
metadata:
  type: user
  fact_type: project
  scope: global
---

# EasyEDA API 使用与硬件设计工作流

## 适用范围

本工作流用于通过 EasyEDA API 操作嘉立创EDA专业版，包括：

- 检查或编辑原理图、PCB、封装和工程文档；
- 元件放置、网络检查、人工规则驱动布线和覆铜；
- ERC/DRC、保存、截图和验证数据留存；
- EasyEDA 扩展开发和 API 调试。

嘉立创EDA的英文名称固定写作 **EasyEDA**。

## 一、开始前必须确认的事项

### 1. 读取 API 说明

- 先读取 EasyEDA 技能的 `SKILL.md`。
- 查 API 时先看 `references/_index.md`，再看对应 `references/classes/<Class>.md`。
- 调用任何方法前确认完整签名、参数类型、返回类型和备注。
- 涉及层、图元类型等枚举时，查 `references/enums/`，不要猜数字值。

### 2. 连接桥接服务

1. 在 `49620–49629` 端口范围查询 `/health`。
2. 必须验证响应中的 `service` 等于 `easyeda-bridge`，不能只凭端口有响应就信任。
3. 查询 `/eda-windows`：
   - 0 个窗口：提示用户检查 EasyEDA 和 `run-api-gateway.eext` 扩展；
   - 1 个窗口：自动使用该窗口；
   - 多个窗口：列出窗口并让用户确认目标，避免改错工程。
4. 首次操作时记录 `activeWindowId`；断线后重新查询窗口，不要继续使用失效 ID。

### 3. 确认工程和文档身份

任何读写操作前都先检查：

- `eda.dmt_Project.getCurrentProjectInfo()`；
- `eda.dmt_SelectControl.getCurrentDocumentInfo()`；
- 当前工程名称；
- 当前文档 UUID 和文档类型；
- 原理图 API 只用于原理图页面，PCB API 只用于 PCB 文档。

对于已有项目，脚本中应加入预期工程名或文档 UUID 校验。身份不匹配时立即停止，不能对“当前打开的任意文档”继续执行。

`openProject()` 可能丢弃当前工程未保存的修改，因此不能为了方便随意切换工程。

## 二、API 执行规则

EasyEDA 代码运行在浏览器环境的异步函数中：

```javascript
async function (eda) {
  // API 操作
  return result;
}
```

必须遵守：

- Promise 返回的方法全部使用 `await`。
- 最终使用 `return` 返回结果；`console.log()` 不会成为桥接结果。
- 不能使用 Node.js 的 `fs`、`path` 等 API。
- 单行桥接代码中不加入注释，避免解析问题。
- 扩展主进程需要提示、存储、窗口或文件操作时使用 `eda.sys_*`，不要使用 `alert()`、`localStorage`、`window.open()` 等普通浏览器方案。
- EasyEDA iframe 内直接使用全局 `eda`，不要使用 `window.parent.eda`。

## 三、坐标和图元修改规则

### 坐标单位

- PCB：1 单位 = 1mil = 0.0254mm。
- 原理图：1 单位 = 0.01inch = 10mil = 0.254mm。

原理图和 PCB 坐标相差 10 倍，是最容易造成整板错位的错误。每次生成位置数据时必须明确单位。

### 图元读取

- 先用 `getAll()` 或按 ID 的 `get()` 读取图元。
- 读取结果只返回任务需要的字段，例如 designator、net、padNumber、坐标、层、线宽和 primitiveId，避免输出整个工程对象。
- 通过元件 primitiveId 前缀映射焊盘所属 designator 时，先确认当前 EasyEDA 版本返回格式仍一致。

### 图元修改

修改 PCB/原理图图元时优先使用官方异步图元模式：

```javascript
const primitive = await eda.pcb_PrimitiveVia.get([primitiveId]);
const asyncPrimitive = primitive.toAsync();
asyncPrimitive.setState_X(newX);
asyncPrimitive.setState_Y(newY);
asyncPrimitive.done();
```

- 创建和修改方法的参数通常不同，不能套用同一参数顺序。
- 层参数使用枚举成员，不使用来源不明的裸数字。
- 批量修改先在内存中生成明确目标列表，并检查数量、designator、网络和边界，再执行写入。

## 四、推荐的原理图工作流

1. 读取工程、页面列表和当前文档状态。
2. 按 designator、网络和功能块盘点元件；确认所有需上 PCB 的器件都有封装。
3. 先完成电源树、保护链和接口定义，再处理辅助控制网络。
4. 使用清晰的网络名，避免跨页依靠不明确的无名连线。
5. 检查电源方向、GPIO 电压、开漏/开集接口、默认上下拉和保护器件额定值。
6. 每个页面分别执行严格 ERC，区分 error 与提示性 warning。
7. ERC 结果符合预期后显式保存文档。
8. 保存原理图页 UUID、ERC 结果和关键网络摘要。

对于 12V PWM 风扇项目，原理图设计详情见全局记忆 `esp32-c6-12v-pwm-fan-hardware-design.md`。

## 五、推荐的 PCB 工作流

### 1. 先审计，后修改

修改前读取并记录：

- PCB UUID、板框范围和层叠；
- 元件数量、designator、坐标和旋转；
- 关键网络的焊盘、走线、过孔和线宽；
- 已有覆铜、安装孔、丝印和 DRC 结果。

不要直接重跑历史“删除、重建、重布线”脚本。`tmp/` 中的脚本是过程证据，不保证能在当前版本上安全重复执行。

### 2. 按功能块放置

推荐顺序：

1. 固定板框、连接器、机械孔和必须伸出板边的器件；
2. 放置输入保护和大电流功率路径；
3. 放置 Buck/LDO 等局部高频电源环路；
4. 放置 MCU/模块并保留天线、USB、按键等禁布区；
5. 放置风扇、继电器、MOSFET 等负载输出区；
6. 最后放反馈、采样、PWM、TACH 等敏感或小信号网络。

### 3. 布线优先级

对于 Buck 电源：

`输入高频环路 > 本地地回路 > SW 到电感 > 输出环路 > 反馈 Kelvin 取样 > 普通信号 > 外观整齐`

对于整板：

- 大电流和浪涌路径先布，线宽和过孔数量按实际电流、铜厚和温升计算；
- SW 节点短、小、远离反馈和天线；
- 输入/输出陶瓷电容贴近对应引脚；
- AGND/PGND 按器件数据手册建立短而明确的本地回流；
- 反馈从输出电容正端 Kelvin 取样；
- 需要换层时，在回流路径旁提供合适的地过孔；
- 底层地平面尽量连续，避免高速或高 di/dt 回流被开槽和长走线切断。

### 4. 分阶段验证

建议每一阶段完成后都执行检查并保留返回值：

1. 机械放置与器件间距；
2. 输入保护及主电源路径；
3. DC-DC 高频环路；
4. 控制和反馈信号；
5. 地平面、缝合过孔和丝印；
6. 最终严格 DRC。

只有当前阶段验证通过，才进入下一阶段。修改关键功率器件后必须重新执行完整 DRC，不能沿用修改前结果。

## 六、保存和证据留存

- 所有写操作完成后显式调用对应文档的 `save()`。
- 保存结果必须检查返回值，不凭界面视觉判断已保存。
- 最终记录：工程名、文档 UUID、保存结果、元件/走线/过孔/覆铜数量、ERC/DRC 结果。
- 需要视觉证据时保存原理图和 PCB 截图；截图不能替代网络和 DRC 数据。
- 可在项目 `artifacts/` 中保存只读验证 JSON 和最终截图，在 `progress.md`、`findings.md` 或验收文档中记录结论。
- 项目文档、API 返回值和截图冲突时，以当前活动文档的实时 API 读取为准，并注明时间。

## 七、安全与失败处理

- 删除 PCB、清空走线、重建覆铜、批量移动元件属于高风险操作，必须先确认精确目标和恢复方式。
- 工作区可能存在用户未保存的修改；不能擅自切换工程、关闭窗口或覆盖文档。
- API 不存在或签名不确定时停止，返回文档查询步骤，不猜方法名或参数。
- API 连续返回 null/权限错误时，确认文档类型、工程状态和方法签名；仍失败则说明可能受 EasyEDA 版本、权限或许可证限制。
- 多窗口环境中，在每个会改变状态的工作阶段前再次确认目标窗口和文档。
- 自动化脚本应具备幂等检查：已存在的图元不重复创建，数量或位置不符合预期时停止。

## 八、完成标准

“EasyEDA 任务完成”至少表示：

- 修改落在正确工程和正确文档；
- 原理图/PCB 已显式保存；
- 严格 ERC/DRC 已在修改后重新运行；
- error 和 warning 已分类说明；
- 关键网络、机械边界和元件数量经实时 API 复核；
- 验证结果和截图已留存；
- 未把 ERC/DRC 为零夸大成硬件电气、EMI、热或浪涌测试通过。

样板仍需使用示波器、电子负载、热像仪/温度探头和浪涌测试设备完成物理验收。
