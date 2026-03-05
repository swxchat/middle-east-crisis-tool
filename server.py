#!/usr/bin/env python3
"""
中东冲突影响分析工具 - 后端API服务器
使用Flask + OpenAI API提供智能分析服务
"""

import os
import json
import logging
from datetime import datetime
from functools import wraps
from typing import Dict, List, Any, Optional

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import openai
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置
CONFIG = {
    'port': int(os.getenv('PORT', 8000)),
    'debug': os.getenv('DEBUG', 'True').lower() == 'true',
    'openai_api_key': os.getenv('OPENAI_API_KEY', ''),
    'openai_model': os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo'),
    'free_daily_limit': int(os.getenv('FREE_DAILY_LIMIT', 3)),
    'cache_duration': int(os.getenv('CACHE_DURATION', 3600)),  # 缓存1小时
}

# 内存中的用户分析记录（生产环境应该用数据库）
user_analyses = {}
analysis_count = 0

# 知识库：中东冲突影响分析
KNOWLEDGE_BASE = {
    "investment": {
        "name": "投资理财",
        "impacts": [
            "避险资产（黄金、美元）价格可能上涨",
            "股市波动性加剧，风险偏好下降",
            "通胀预期上升，实际利率受影响",
            "新兴市场资本可能外流"
        ],
        "suggestions": [
            "适当增加黄金等避险资产配置（建议5-10%）",
            "避免重仓单一板块，分散投资",
            "保持一定现金流动性（建议20-30%）",
            "关注美联储政策变化和美元走势",
            "考虑通胀挂钩债券或大宗商品"
        ]
    },
    "foreign-trade": {
        "name": "外贸进出口",
        "impacts": [
            "红海航运风险上升，航线可能调整",
            "海运保险费率可能上调10-30%",
            "供应链延迟风险增加，交货期不稳定",
            "部分中东市场订单可能暂停或取消"
        ],
        "suggestions": [
            "与客户沟通可能的延误，提前管理预期",
            "考虑替代运输路线（绕行好望角等）",
            "购买足额货运保险，关注战争险条款",
            "关注主要港口状态（阿联酋、沙特等）",
            "建立应急供应商网络，分散风险"
        ]
    },
    "stock": {
        "name": "股票基金",
        "impacts": [
            "能源板块（石油、天然气）可能受益",
            "军工、国防板块关注度上升",
            "航空、旅游、航运板块承压",
            "科技股可能受避险情绪影响"
        ],
        "suggestions": [
            "能源、军工板块可适度关注，但不宜追高",
            "航空、旅游板块建议暂时回避或减仓",
            "控制整体仓位在合理水平（建议70%以下）",
            "设置止损点，防范突发风险",
            "关注ETF等工具进行板块轮动"
        ]
    },
    "travel": {
        "name": "旅行留学",
        "impacts": [
            "中东地区旅行风险等级提升",
            "机票价格可能因航线调整而波动",
            "部分国家签证政策可能收紧",
            "旅行保险可能增加战争风险除外条款"
        ],
        "suggestions": [
            "暂缓前往冲突地区及周边国家",
            "如必须出行，购买包含战争风险的旅行保险",
            "关注外交部领事司的安全提醒",
            "准备应急联系方式和当地使领馆信息",
            "考虑推迟或改变旅行计划"
        ]
    },
    "energy": {
        "name": "能源化工",
        "impacts": [
            "石油、天然气供应可能受影响",
            "能源价格波动性大幅增加",
            "化工原料供应链可能中断",
            "新能源替代需求可能加速"
        ],
        "suggestions": [
            "锁定部分远期价格，对冲短期波动",
            "开发替代供应商，减少单一来源依赖",
            "关注OPEC+会议和主要产油国表态",
            "准备应急预案，包括库存管理和替代能源",
            "考虑期货等金融工具进行风险管理"
        ]
    }
}

def require_openai_api_key(f):
    """装饰器：检查OpenAI API密钥"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not CONFIG['openai_api_key']:
            return jsonify({
                'error': 'OpenAI API密钥未配置',
                'message': '请设置OPENAI_API_KEY环境变量'
            }), 503
        return f(*args, **kwargs)
    return decorated_function

def rate_limit(f):
    """简单的速率限制装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 这里可以添加更复杂的速率限制逻辑
        # 目前只检查免费次数限制
        client_ip = request.remote_addr
        today = datetime.now().strftime('%Y-%m-%d')
        
        if client_ip not in user_analyses:
            user_analyses[client_ip] = {'date': today, 'count': 0}
        
        if user_analyses[client_ip]['date'] != today:
            user_analyses[client_ip] = {'date': today, 'count': 0}
        
        if user_analyses[client_ip]['count'] >= CONFIG['free_daily_limit']:
            return jsonify({
                'error': '免费次数已用完',
                'message': f'今日免费分析次数已用完（{CONFIG["free_daily_limit"]}次），请升级专业版或明天再来',
                'upgrade_url': '/upgrade'
            }), 429
        
        user_analyses[client_ip]['count'] += 1
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """首页"""
    return send_from_directory('.', 'index.html')

@app.route('/api/analyze', methods=['POST'])
@rate_limit
@require_openai_api_key
def analyze():
    """
    分析API端点
    请求格式：
    {
        "industry": "investment",
        "user_input": "我持有新能源股票和黄金ETF",
        "focus_area": "股市波动、避险资产"
    }
    """
    global analysis_count
    
    try:
        data = request.json
        industry = data.get('industry', '')
        user_input = data.get('user_input', '')
        focus_area = data.get('focus_area', '')
        
        if not industry:
            return jsonify({'error': '请选择行业/场景'}), 400
        
        # 记录分析
        analysis_count += 1
        logger.info(f"分析请求 #{analysis_count}: industry={industry}, focus={focus_area}")
        
        # 使用OpenAI生成分析
        analysis_result = generate_ai_analysis(industry, user_input, focus_area)
        
        # 构建响应
        response = {
            'success': True,
            'analysis_id': f'MIDEAST{analysis_count:06d}',
            'timestamp': datetime.now().isoformat(),
            'industry': industry,
            'industry_name': KNOWLEDGE_BASE.get(industry, {}).get('name', '其他行业'),
            'free_analysis_used': user_analyses.get(request.remote_addr, {}).get('count', 0),
            'free_analysis_remaining': CONFIG['free_daily_limit'] - user_analyses.get(request.remote_addr, {}).get('count', 0),
            'result': analysis_result,
            'upgrade_prompt': {
                'available': True,
                'message': '解锁深度报告，获取详细数据图表和实时监控',
                'price': 9.9,
                'original_price': 29.9,
                'discount_until': '2026-03-12'
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"分析出错: {str(e)}")
        return jsonify({
            'error': '分析失败',
            'message': str(e),
            'fallback': True
        }), 500

def generate_ai_analysis(industry: str, user_input: str, focus_area: str) -> Dict[str, Any]:
    """使用OpenAI生成智能分析"""
    
    # 构建系统提示
    system_prompt = """你是一个专业的地缘政治风险分析师，专门分析中东冲突对全球经济和个人投资的影响。
请基于用户提供的行业和信息，给出专业、实用、可操作的分析和建议。
注意：分析要客观、理性，避免过度恐慌，但也要充分提示风险。
最后，用中文回答，保持专业但易懂的风格。"""
    
    # 构建用户提示
    industry_info = KNOWLEDGE_BASE.get(industry, KNOWLEDGE_BASE.get('investment', {}))
    industry_name = industry_info.get('name', '相关领域')
    
    user_prompt = f"""
分析请求：
- 行业/场景：{industry_name}
- 用户具体情况：{user_input if user_input else '未提供具体信息'}
- 关注重点：{focus_area if focus_area else '未指定关注点'}

请从以下几个方面进行分析：
1. 风险等级评估（高/中/低）及理由
2. 具体影响分析（分点说明）
3. 避险建议与策略（可操作的具体建议）
4. 未来1-3个月趋势预测
5. 潜在机会（如果有的话）
6. 推荐关注的信息源和数据

请用以下JSON格式返回结果：
{{
    "risk_level": "高/中/低",
    "risk_reason": "风险等级的理由",
    "impacts": ["影响1", "影响2", ...],
    "suggestions": ["建议1", "建议2", ...],
    "trends": {{
        "short_term": "短期（1-2周）趋势",
        "medium_term": "中期（1个月）趋势", 
        "long_term": "长期（3个月）趋势"
    }},
    "opportunities": ["机会1", "机会2", ...],
    "resources": ["资源1", "资源2", ...],
    "summary": "总体摘要（100字以内）"
}}
"""
    
    try:
        # 初始化OpenAI客户端
        openai.api_key = CONFIG['openai_api_key']
        
        # 调用OpenAI API
        response = openai.ChatCompletion.create(
            model=CONFIG['openai_model'],
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        # 解析响应
        ai_response = response.choices[0].message.content
        
        # 尝试解析JSON
        try:
            import re
            # 提取JSON部分
            json_match = re.search(r'\{.*\}', ai_response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                # 如果不是有效的JSON，使用备用方案
                result = create_fallback_analysis(industry, user_input, focus_area)
        except json.JSONDecodeError:
            # JSON解析失败，使用备用方案
            result = create_fallback_analysis(industry, user_input, focus_area)
        
        return result
        
    except Exception as e:
        logger.warning(f"OpenAI调用失败: {str(e)}，使用备用分析")
        return create_fallback_analysis(industry, user_input, focus_area)

def create_fallback_analysis(industry: str, user_input: str, focus_area: str) -> Dict[str, Any]:
    """备用分析方案（当OpenAI不可用时）"""
    
    industry_info = KNOWLEDGE_BASE.get(industry, KNOWLEDGE_BASE.get('investment', {}))
    industry_name = industry_info.get('name', '相关领域')
    
    # 基于知识库生成基础分析
    risk_levels = ['高风险', '中高风险', '中等风险']
    risk_reasons = [
        '中东冲突升级导致全球市场不确定性增加',
        '地缘政治风险上升，避险情绪升温',
        '供应链和能源供应可能受影响'
    ]
    
    # 简单的风险计算（基于行业）
    risk_index = min(len(risk_levels) - 1, list(KNOWLEDGE_BASE.keys()).index(industry) if industry in KNOWLEDGE_BASE else 0)
    
    return {
        "risk_level": risk_levels[risk_index],
        "risk_reason": risk_reasons[risk_index],
        "impacts": industry_info.get('impacts', ['具体影响需进一步分析']),
        "suggestions": industry_info.get('suggestions', ['建议保持谨慎，关注局势发展']),
        "trends": {
            "short_term": "市场情绪波动，避险资产可能上涨",
            "medium_term": "局势逐渐明朗，影响传导至实体经济",
            "long_term": "新平衡形成，需关注长期结构性变化"
        },
        "opportunities": [
            "避险资产配置机会",
            "能源、军工等板块结构性机会",
            "供应链重构带来的商业机会"
        ],
        "resources": [
            "央视新闻国际频道",
            "路透社、彭博社相关报道",
            "布伦特原油、黄金价格实时数据",
            "外交部领事安全提醒"
        ],
        "summary": f"中东冲突对{industry_name}领域带来不确定性，建议保持谨慎，适当调整策略应对风险，同时关注可能的结构性机会。"
    }

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """获取统计信息"""
    global analysis_count
    
    return jsonify({
        'total_analyses': analysis_count,
        'free_daily_limit': CONFIG['free_daily_limit'],
        'server_time': datetime.now().isoformat(),
        'industries_available': list(KNOWLEDGE_BASE.keys())
    })

@app.route('/api/upgrade', methods=['POST'])
def upgrade():
    """升级到专业版（模拟）"""
    data = request.json
    email = data.get('email', '')
    plan = data.get('plan', 'pro')
    
    if not email:
        return jsonify({'error': '请提供邮箱地址'}), 400
    
    # 这里应该集成支付系统
    # 现在只是模拟
    return jsonify({
        'success': True,
        'order_id': f'UPG{datetime.now().strftime("%Y%m%d%H%M%S")}',
        'plan': plan,
        'price': 9.9 if plan == 'pro' else 29.9,
        'message': '请前往支付页面完成支付',
        'payment_url': 'https://example.com/payment'  # 实际应替换为真实支付链接
    })

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'analyses_today': analysis_count,
        'openai_configured': bool(CONFIG['openai_api_key'])
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '未找到资源'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    logger.info(f"启动中东冲突影响分析工具服务器...")
    logger.info(f"端口: {CONFIG['port']}")
    logger.info(f"调试模式: {CONFIG['debug']}")
    logger.info(f"OpenAI配置: {'已配置' if CONFIG['openai_api_key'] else '未配置'}")
    
    app.run(
        host='0.0.0.0',
        port=CONFIG['port'],
        debug=CONFIG['debug']
    )