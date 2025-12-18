# 在backend.py的API路由部分添加：

@app.route('/api/enable', methods=['POST'])
def update_enable():
    """更新逻辑使能状态"""
    data = request.json
    logic_type = data.get('type', 'HIGH')  # HIGH or LOW
    enable = data.get('enable', True)
    condition_met = data.get('condition_met', True)

    result = flow_engine.update_enable_status(logic_type, enable, condition_met)
    return jsonify(result)


@app.route('/api/switch/manual_with_source', methods=['POST'])
def manual_switch_with_source():
    """带命令源的手动切换"""
    data = request.json
    switch_type = data.get('type', 'HIGH_TO_LOW')
    command_source = data.get('source', '站控')  # 站控 or 中心

    result = flow_engine.manual_switch(switch_type, command_source)
    return jsonify(result)


@app.route('/api/scenario/detail', methods=['POST'])
def run_detail_scenario():
    """运行详细场景（复现原始场景）"""
    data = request.json
    scenario = data.get('scenario', 'normal')

    scenarios_map = {
        'high1': 'high_flow_scenario_1',
        'high2': 'high_flow_scenario_2',
        'low1': 'low_flow_scenario_1',
        'low2': 'low_flow_scenario_2',
        'normal': 'normal'
    }

    scenario_name = scenarios_map.get(scenario, 'normal')
    result = flow_engine.run_scenario(scenario_name)
    return jsonify(result)


@app.route('/api/history/switches', methods=['GET'])
def get_switch_history():
    """获取切换历史"""
    history = flow_engine.switch_history[-20:] if flow_engine.switch_history else []
    return jsonify(history)