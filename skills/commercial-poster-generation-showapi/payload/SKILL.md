---
name: commercial-poster-generation-showapi
description: 基于用户上传的基底参考图（人像/产品/风景/LOGO）与完整设计需求，经意图校验、提示词专业优化、高清生图与商业级视觉质检，一键生成符合电商、品牌宣传、新媒体投放标准的8K高清商用海报；支持单幅/双格/四宫格排版与5种宽高比，输出海报URL、质检报告与缺陷清单，适用于电商营销、新媒体内容、图片创作场景
dependency:
  python: []
---

# 新媒体电商品牌宣传海报

## 任务目标
- 依托用户上传的海报核心基底参考图与设计需求，一键生成符合商用标准的高清海报
- 具备意图校验与参数解析、提示词专业优化、高清海报生成、生成状态轮询、商业级视觉质检五大能力
- 支持单幅、双格2宫格、四格2×2四宫格排版，适配 1:1、3:4、4:3、16:9、9:16 五种宽高比
- 触发场景：电商营销（新品宣传/产品展示）、新媒体内容（小红书/公众号配图）、图片创作（品牌海报设计）

## 能力组成

### 能力流程描述
本技能为标准化商业海报生成工作流，由 5 个串行能力模块组成，数据以结构化字段自动流转，全程无需人工干预：

1. **意图校验与参数解析**：接收参考图URL、设计需求 prompt、宫格排版 grid_num、宽高比 aspect_ratio，完成合法性校验（宫格非法值自动降级为1）与设计意图深度解析，输出 validated_params（校验后参数，含宫格降级记录与实际应用比例）、design_constraints（设计约束）、structured_intent（结构化设计意图：核心目标/视觉风格/配色/排版/光影/文字要求）。

2. **提示词专业优化**：基于上游校验结果，将用户设计需求融合排版规则与硬性生图规则，产出 optimized_prompt（专业优化后的正向生图提示词）与 negative_prompt（反向提示词，排除裁切/畸形/水印/模糊等缺陷）。

3. **启动高清海报生成**：以优化后正向提示词、反向提示词、参考图、实际应用宽高比为入参调用高清生图引擎，提交海报生成任务。

4. **轮询海报生成状态**：对生图任务自动轮询（超时120秒、间隔5秒），直至任务状态为 SUCCEEDED，提取最终海报 result_url。

5. **商业级视觉质检诊断**：对生成海报执行五维严格质检——①主体完整保留（无裁切/替换/扭曲/缺失）②文字规整清晰（中文无畸形/颠倒/错乱，图文层级分明）③画面纯净度（无畸变/模糊/噪点/水印/杂物/穿帮）④排版合规性（指定宫格排版、无缝拼接无白色分割线）⑤8K超高清标准（色调/光影/画风统一，细节锐利），输出 quality_report（综合评分/等级/合规状态/各维度评分）与 defect_list（按严重程度排序的缺陷清单及修改建议）。

人机协作节点：用户仅需在起点提供参考图与设计需求；若质检发现缺陷（综合等级为 C/D），可参考 defect_list 中 modification_suggestion 优化 prompt 后重新发起生成。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a38b13e3c51f2dc1a02136c/snapshot/flow_chart/8d136e8da7.jpg?t=1783303975)

```mermaid
flowchart TD
    A["用户输入<br/>reference_image(参考图URL) / prompt(设计需求)<br/>grid_num(宫格 1/2/4) / aspect_ratio(宽高比)"] --> B["step_1 意图校验与参数解析<br/>输出: validated_params / design_constraints / structured_intent"]
    B --> C["step_2 提示词专业优化<br/>输出: optimized_prompt / negative_prompt"]
    C --> D["step_3 启动高清海报生成<br/>调用高清生图引擎提交任务"]
    D --> E["step_4 轮询海报生成状态<br/>超时120s / 间隔5s"]
    E -->|"task_status === 'SUCCEEDED'"| F["step_5 商业级视觉质检诊断<br/>五维质检: 主体/文字/纯净度/排版/画质"]
    E -->|"超时或失败"| X["终止并返回失败原因"]
    F --> G["最终输出<br/>poster_url / quality_report / defect_list<br/>validated_params / structured_intent<br/>optimized_prompt / negative_prompt"]
```

## 前置准备
- 输入材料：海报核心基底参考图 URL（支持人像、实物产品、风景、品牌LOGO）+ 完整设计需求描述
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a38b13e3c51f2dc1a02136c"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   获取海报核心基底参考图 URL（必填，支持人像、实物产品、风景、品牌LOGO）；梳理完整设计需求（必填）：海报用途、视觉风格、投放场景、主辅配色、版式布局、整体氛围、材质肌理、光影质感、文字排版要求；确认宫格排版（1=单幅/2=双格/4=四格，默认1）与宽高比（默认3:4）。

2. **异步提交生成任务**
   调用脚本异步执行海报生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --reference-image "https://oss.showapi.com/doc/4888/2/8d6cc45a3227_1779938008066.jpg?x-oss-process=image/resize,p_100" --prompt "新品宣传海报，ins极简奶油风，低饱和暖米色配色，柔和漫射柔光，充足留白，适配小红书竖版投放" --grid-num 1 --aspect-ratio 3:4 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 poster_url 获取海报图片，结合 quality_report（综合评分/等级/合规状态/五维评分）与 defect_list（缺陷清单及修改建议）判断是否达到商用标准；若综合等级为 C（需优化）或 D（不合格），依据 modification_suggestion 调整 prompt 后重新生成。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是图片（poster_url 海报大图），辅以质检评分卡片与缺陷清单。

## 使用示例
### 示例1：小红书新品宣传海报
- 输入：上传产品基底图 + 需求"新品宣传海报，ins极简奶油风，低饱和暖米色配色，柔和漫射柔光，充足留白，适配小红书竖版投放"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：竖版3:4单幅8K高清商用海报 + 五维质检报告 + 优化前后提示词
- 配置要点：grid_num=1，aspect_ratio=3:4

### 示例2：电商四宫格产品展示图
- 输入：上传实物产品图，生成2×2四宫格多角度展示图，用于电商详情页
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：四格2×2宫格高清海报（无缝拼接、无白色分割线）+ 排版合规质检
- 配置要点：grid_num=4，aspect_ratio=1:1，prompt 注明多角度展示与统一光影

### 示例3：品牌LOGO横版宣传海报
- 输入：上传品牌LOGO，生成16:9横版品牌宣传海报，用于发布会大屏/官网Banner
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：横版16:9高清商用海报 + 商业级质检报告与缺陷清单
- 配置要点：grid_num=1，aspect_ratio=16:9，prompt 注明品牌调性与文字排版要求

## 生成效果示例
### 描述
该技能实际运行后输出一份完整的商用海报交付包：
- **poster_url**：最终生成的8K高清商用海报图片URL（单幅/双格/四宫格，按指定宽高比输出），可直接下载用于电商详情页与社媒投放；
- **quality_report**：商业级视觉质检报告，含综合评分（0-100）、综合等级（A-商业级合格/B-可用/C-需优化/D-不合格）、合规状态，以及主体完整性、文字清晰度、排版合规性、画面纯净度、画质标准五维评分；
- **defect_list**：按严重程度排序的缺陷清单，每条含缺陷编号、所属维度、位置、描述与修改建议；
- **validated_params / structured_intent / optimized_prompt / negative_prompt**：完整回显校验后参数（含宫格降级记录）、结构化设计意图与优化前后提示词，便于复用与二次调整。

可视化呈现：HTML 页面重点展示海报大图，辅以质检评分卡片与缺陷列表。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![生成效果案例1：ins极简奶油风新品宣传海报](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a38b13e3c51f2dc1a02136c/snapshot/caseImgs/35def8516d.png?t=1782462939)

![生成效果案例2](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a38b13e3c51f2dc1a02136c/snapshot/caseImgs/1e2c529864.png?t=1782462940)

![生成效果案例3](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a38b13e3c51f2dc1a02136c/snapshot/caseImgs/6277a5bb55.png?t=1782465942)

![生成效果案例4](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6a38b13e3c51f2dc1a02136c/snapshot/caseImgs/8c99681dd9.png?t=1783654042)

接口返回 JSON 实际形态示例：

```json
{
  "showapi_res_body": {
    "poster_url": "https://oss.showapi.com/.../poster_xxx.png",
    "quality_report": {
      "overall_score": 95,
      "overall_grade": "A",
      "compliance_status": "合规",
      "dimension_scores": {
        "subject_integrity": 98,
        "text_clarity": 95,
        "layout_compliance": 96,
        "image_purity": 94,
        "quality_standard": 93
      }
    },
    "defect_list": [],
    "validated_params": {
      "reference_image": "https://oss.showapi.com/doc/4888/2/8d6cc45a3227_1779938008066.jpg?x-oss-process=image/resize,p_100",
      "grid_num": 1,
      "grid_num_original": 1,
      "grid_num_degraded": false,
      "aspect_ratio": "3:4",
      "aspect_ratio_applied": "3:4",
      "degradation_reason": ""
    },
    "structured_intent": {
      "core_objective": "新品宣传海报",
      "design_purpose": "电商营销推广",
      "visual_style": "ins极简奶油风",
      "color_palette": ["低饱和暖米色", "奶油白"],
      "layout_preference": "充足留白、竖版构图",
      "lighting_atmosphere": "柔和漫射柔光",
      "text_requirements": "中文规整清晰、图文层级分明"
    },
    "optimized_prompt": "（专业优化后的正向生图提示词：融合意图+排版+硬性规则）",
    "negative_prompt": "（专业反向提示词：排除裁切/畸形/水印/模糊等）"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交海报生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "poster_url": "最终生成的商用海报图片URL",
    "quality_report": {
      "overall_score": 95,
      "overall_grade": "A",
      "compliance_status": "合规",
      "dimension_scores": {
        "subject_integrity": 98,
        "text_clarity": 95,
        "layout_compliance": 96,
        "image_purity": 94,
        "quality_standard": 93
      }
    },
    "defect_list": [
      {
        "defect_id": "DEF-001",
        "dimension": "text_clarity",
        "severity": "轻微",
        "location": "主标题区域",
        "description": "标题文字边缘轻微模糊",
        "modification_suggestion": "在 prompt 中提高文字锐度与清晰度要求后重新生成"
      }
    ],
    "validated_params": {
      "reference_image": "参考图URL",
      "grid_num": 1,
      "grid_num_original": 1,
      "grid_num_degraded": false,
      "aspect_ratio": "3:4",
      "aspect_ratio_applied": "3:4",
      "degradation_reason": ""
    },
    "structured_intent": {
      "core_objective": "新品宣传海报",
      "design_purpose": "电商营销推广",
      "visual_style": "ins极简奶油风",
      "color_palette": ["低饱和暖米色", "奶油白"],
      "layout_preference": "充足留白、竖版构图",
      "lighting_atmosphere": "柔和漫射柔光",
      "text_requirements": "中文规整清晰、图文层级分明"
    },
    "optimized_prompt": "专业优化后的正向生图提示词（融合意图+排版+硬性规则）",
    "negative_prompt": "专业反向提示词（排除裁切/畸形/水印/模糊等）"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. reference_image 与 prompt 为必填项；prompt 需完整描述海报用途、视觉风格、投放场景、主辅配色、版式布局、整体氛围、材质肌理、光影质感、文字排版要求等设计需求，描述越完整，生成效果越可控。
2. grid_num 仅支持 1（单幅）、2（双格2宫格）、4（四格2×2四宫格），非法值自动降级为 1；aspect_ratio 可选 1:1、3:4、4:3、16:9、9:16，未传入默认 3:4。
3. 所有任务**强制异步执行**，不支持同步模式。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 质检报告（综合评分、等级、五维评分）与缺陷清单仅作参考；若综合等级为 C（需优化）或 D（不合格），建议依据 modification_suggestion 调整 prompt 后重新生成。
6. 单次调用预估价格 0.22 元，实际计费按输出内容消耗 token 多少有所浮动。
7. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。