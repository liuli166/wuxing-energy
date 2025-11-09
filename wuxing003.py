from flask import Flask, request, jsonify, render_template
import sxtwl
from datetime import datetime
import math

app = Flask(__name__)

# 天干地支映射表
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 五行与天干的映射
WUXING_MAP = {
    '甲': '木', '乙': '木', '丙': '火', '丁': '火', '戊': '土',
    '己': '土', '庚': '金', '辛': '金', '壬': '水', '癸': '水'
}

# 五行与地支的映射
DIZHI_WUXING = {
    '寅': '木', '卯': '木', '巳': '火', '午': '火',
    '辰': '土', '戌': '土', '丑': '土', '未': '土',
    '申': '金', '酉': '金', '子': '水', '亥': '水'
}

# 天干英文映射
TIAN_GAN_EN = {
    '甲': 'Jia', '乙': 'Yi', '丙': 'Bing', '丁': 'Ding', '戊': 'Wu',
    '己': 'Ji', '庚': 'Geng', '辛': 'Xin', '壬': 'Ren', '癸': 'Gui'
}

# 地支英文映射
DI_ZHI_EN = {
    '子': 'Zi', '丑': 'Chou', '寅': 'Yin', '卯': 'Mao', '辰': 'Chen',
    '巳': 'Si', '午': 'Wu', '未': 'Wei', '申': 'Shen', '酉': 'You',
    '戌': 'Xu', '亥': 'Hai'
}

# 五行英文映射
WUXING_EN = {
    '木': 'Wood', '火': 'Fire', '土': 'Earth', '金': 'Metal', '水': 'Water'
}

def get_ganzhi_from_date(year, month, day, hour=0):
    """根据日期获取天干地支"""
    day_obj = sxtwl.fromSolar(year, month, day)

    # 获取年、月、日的天干地支
    year_gz = day_obj.getYearGZ()
    month_gz = day_obj.getMonthGZ()
    day_gz = day_obj.getDayGZ()

    # 转换为汉字
    year_gan = TIAN_GAN[year_gz.tg]
    year_zhi = DI_ZHI[year_gz.dz]
    month_gan = TIAN_GAN[month_gz.tg]
    month_zhi = DI_ZHI[month_gz.dz]
    day_gan = TIAN_GAN[day_gz.tg]
    day_zhi = DI_ZHI[day_gz.dz]

    return {
        'year': f"{year_gan}{year_zhi}",
        'month': f"{month_gan}{month_zhi}",
        'day': f"{day_gan}{day_zhi}",
        'year_gan': year_gan,
        'year_zhi': year_zhi,
        'month_gan': month_gan,
        'month_zhi': month_zhi,
        'day_gan': day_gan,
        'day_zhi': day_zhi
    }

def calculate_element_energies(ganzhi_dict):
    """计算五行能量"""
    energies = {'wood': 30, 'fire': 30, 'earth': 30, 'metal': 30, 'water': 30}

    # 年柱天干五行
    year_gan_wuxing = WUXING_MAP.get(ganzhi_dict['year_gan'], '')
    if year_gan_wuxing == '木': energies['wood'] += 25
    elif year_gan_wuxing == '火': energies['fire'] += 25
    elif year_gan_wuxing == '土': energies['earth'] += 25
    elif year_gan_wuxing == '金': energies['metal'] += 25
    elif year_gan_wuxing == '水': energies['water'] += 25

    # 年柱地支五行
    year_zhi_wuxing = DIZHI_WUXING.get(ganzhi_dict['year_zhi'], '')
    if year_zhi_wuxing == '木': energies['wood'] += 20
    elif year_zhi_wuxing == '火': energies['fire'] += 20
    elif year_zhi_wuxing == '土': energies['earth'] += 20
    elif year_zhi_wuxing == '金': energies['metal'] += 20
    elif year_zhi_wuxing == '水': energies['water'] += 20

    # 月柱天干五行
    month_gan_wuxing = WUXING_MAP.get(ganzhi_dict['month_gan'], '')
    if month_gan_wuxing == '木': energies['wood'] += 15
    elif month_gan_wuxing == '火': energies['fire'] += 15
    elif month_gan_wuxing == '土': energies['earth'] += 15
    elif month_gan_wuxing == '金': energies['metal'] += 15
    elif month_gan_wuxing == '水': energies['water'] += 15

    # 日柱天干五行（代表本人）
    day_gan_wuxing = WUXING_MAP.get(ganzhi_dict['day_gan'], '')
    if day_gan_wuxing == '木': energies['wood'] += 30
    elif day_gan_wuxing == '火': energies['fire'] += 30
    elif day_gan_wuxing == '土': energies['earth'] += 30
    elif day_gan_wuxing == '金': energies['metal'] += 30
    elif day_gan_wuxing == '水': energies['water'] += 30

    # 确保能量值在合理范围内
    for element in energies:
        energies[element] = min(max(energies[element], 10), 95)

    return energies

def get_dominant_element(energies):
    """获取主导五行"""
    return max(energies, key=energies.get)

def get_day_master_description(day_gan):
    """获取日主描述"""
    day_master_map = {
        '甲': '木命人（阳木）', '乙': '木命人（阴木）',
        '丙': '火命人（阳火）', '丁': '火命人（阴火）',
        '戊': '土命人（阳土）', '己': '土命人（阴土）',
        '庚': '金命人（阳金）', '辛': '金命人（阴金）',
        '壬': '水命人（阳水）', '癸': '水命人（阴水）'
    }

    day_master_en_map = {
        '甲': 'Wood (Yang)', '乙': 'Wood (Yin)',
        '丙': 'Fire (Yang)', '丁': 'Fire (Yin)',
        '戊': 'Earth (Yang)', '己': 'Earth (Yin)',
        '庚': 'Metal (Yang)', '辛': 'Metal (Yin)',
        '壬': 'Water (Yang)', '癸': 'Water (Yin)'
    }

    zh_desc = day_master_map.get(day_gan, '未知命格')
    en_desc = day_master_en_map.get(day_gan, 'Unknown')

    return f"{zh_desc} / {en_desc}"

@app.route('/')
def index():
    """主页面 - 返回HTML"""
    return render_template('index.html')

@app.route('/api/calculate-energy', methods=['POST'])
def calculate_energy():
    """计算五行能量的API"""
    try:
        data = request.get_json()
        year = int(data['year'])
        month = int(data['month'])
        day = int(data['day'])
        hour = data.get('hour', 0)

        # 获取天干地支
        ganzhi = get_ganzhi_from_date(year, month, day, hour)

        # 计算五行能量
        energies = calculate_element_energies(ganzhi)

        # 获取主导五行
        dominant_element = get_dominant_element(energies)

        # 获取日主描述
        day_master_desc = get_day_master_description(ganzhi['day_gan'])

        # 构建八字信息
        bazi_data = {
            'text': f"{ganzhi['year']}年 {ganzhi['month']}月 {ganzhi['day']}日",
            'dayMaster': f"{ganzhi['day_gan']}",
            'dayMasterEn': TIAN_GAN_EN.get(ganzhi['day_gan'], ''),
            'destinyPattern': f"{ganzhi['year_gan']}{ganzhi['year_zhi']}命"
        }

        result = {
            'success': True,
            'energies': energies,
            'dominantElement': dominant_element,
            'dayMasterDescription': day_master_desc,
            'bazi': bazi_data,
            'ganzhi': ganzhi
        }

    except Exception as e:
        result = {
            'success': False,
            'error': str(e)
        }

    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)