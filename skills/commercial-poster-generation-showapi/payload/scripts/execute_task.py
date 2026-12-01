#!/usr/bin/env python3
"""
新媒体电商品牌宣传海报 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --reference-image "参考图URL" --prompt "设计需求描述"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 海报生成工作流执行接口地址（flow_id: 6a38b13e3c51f2dc1a02136c）
EXECUTE_URL = "https://route.showapi.com/flow/execute/6a38b13e3c51f2dc1a02136c"

# 宫格排版合法枚举：1=单幅，2=双格2宫格，4=四格2×2四宫格
VALID_GRID_NUMS = (1, 2, 4)
# 成品图像宽高比合法枚举
VALID_ASPECT_RATIOS = ("1:1", "3:4", "4:3", "16:9", "9:16")


def execute_task(
    reference_image: str,
    prompt: str,
    grid_num: int = 1,
    aspect_ratio: str = "3:4",
    mode: str = "async"
) -> dict:
    """
    执行新媒体电商品牌宣传海报生成任务

    工作流链路：意图校验与参数解析 → 提示词专业优化 → 高清海报生成
              → 轮询生成状态 → 商业级视觉质检诊断

    Args:
        reference_image: 海报核心基底参考图URL（必填），支持人像、实物产品、风景、品牌LOGO
        prompt: 完整设计需求描述（必填），含海报用途、视觉风格、投放场景、主辅配色、
                版式布局、整体氛围、材质肌理、光影质感、文字排版要求等
        grid_num: 宫格排版枚举，1=单幅，2=双格2宫格，4=四格2×2四宫格；非法值自动降级为1，默认1
        aspect_ratio: 成品图像宽高比，可选 1:1、3:4、4:3、16:9、9:16，默认3:4
        mode: 调用模式 async 或 sync（本技能标准流程强制异步，请传 async）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应

    Raises:
        ValueError: AppKey 为空或必填参数缺失时抛出
        Exception: 网络请求失败或 API 业务错误时抛出
    """
    # 0. 必填参数校验与数据清洗
    if not reference_image or not str(reference_image).strip():
        raise ValueError("reference_image（海报核心基底参考图URL）为必填项，不能为空。")
    if not prompt or not str(prompt).strip():
        raise ValueError("prompt（完整设计需求描述）为必填项，不能为空。")

    # 宫格非法值自动降级为 1（与服务端校验规则保持一致）
    if grid_num not in VALID_GRID_NUMS:
        print(f"[参数清洗] grid_num={grid_num} 非法（仅支持 1/2/4），自动降级为 1")
        grid_num = 1

    # 宽高比非法值回退为默认 3:4
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        print(f"[参数清洗] aspect_ratio={aspect_ratio} 非法（支持 {'、'.join(VALID_ASPECT_RATIOS)}），回退为默认 3:4")
        aspect_ratio = "3:4"

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "reference_image": str(reference_image).strip(),
        "prompt": str(prompt).strip(),
        "grid_num": grid_num,
        "aspect_ratio": aspect_ratio
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{EXECUTE_URL}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="新媒体电商品牌宣传海报 - 执行任务（异步提交海报生成）")
    parser.add_argument("--reference-image", "-i", required=True,
                        help="海报核心基底参考图URL（必填），支持人像、实物产品、风景、品牌LOGO")
    parser.add_argument("--prompt", "-p", required=True,
                        help="完整设计需求描述（必填）：海报用途、视觉风格、投放场景、配色、版式、氛围、光影、文字排版等")
    parser.add_argument("--grid-num", "-g", type=int, default=1,
                        help="宫格排版：1=单幅，2=双格2宫格，4=四格2×2四宫格；非法值自动降级为1，默认1")
    parser.add_argument("--aspect-ratio", "-a", default="3:4",
                        choices=list(VALID_ASPECT_RATIOS),
                        help="成品图像宽高比，默认3:4")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（本技能标准流程强制异步）")

    args = parser.parse_args()

    result = execute_task(
        reference_image=args.reference_image,
        prompt=args.prompt,
        grid_num=args.grid_num,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()