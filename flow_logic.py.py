# flow_logic.py - 完全复现1.py和2.py的原始逻辑
import time
import random
from datetime import datetime


class IntelligentFlowSwitch:
    """智能流量切换控制引擎 - 完全复现原始逻辑"""

    def __init__(self):
        # ========== 高流量切换逻辑（来自1.py）==========
        # 状态变量
        self.FHL_SW_EN = True  # 高流量切换逻辑投用
        self.FHL_SW_MZ = True  # 高流量切换条件满足

        # 触发源状态
        self.FHL_SW_ALM = False  # 流量高报警（>14000）
        self.FHL_SW_HHALM = False  # 流量高高报警（>16000）
        self.站控切换命令_H = False  # 高流量站控切换命令
        self.中心切换命令_H = False  # 高流量中心切换命令

        # 定时器状态
        self.ton14_start_H = None  # 高报警延时30s定时器
        self.ton12_start_H = None  # 高高报警延时5s定时器

        # 上升沿触发辅助变量
        self.last_or_result_H = False
        self.S_H_SW_EXE = False  # 高流量切换执行指令（脉冲式）

        # ========== 低流量切换逻辑（来自2.py）==========
        # 状态变量
        self.FLL_SW_EN = True  # 低流量切换逻辑投用
        self.FLL_SW_MZ = True  # 低流量切换条件满足

        # 触发源状态
        self.FLL_SW_ALM = False  # 流量低报警（<9000）
        self.FLL_SW_LLALM = False  # 流量低低报警（<7000）
        self.站控切换命令_L = False  # 低流量站控切换命令
        self.中心切换命令_L = False  # 低流量中心切换命令

        # 定时器状态
        self.ton14_start_L = None  # 低报警延时30s定时器
        self.ton12_start_L = None  # 低低报警延时5s定时器

        # 上升沿触发辅助变量
        self.last_or_result_L = False
        self.S_L_SW_EXE = False  # 低流量切换执行指令（脉冲式）

        # ========== 公共参数 ==========
        self.current_flow = 12000  # 当前流量值
        self.high_limit = 14000  # 高报警限值
        self.high_high_limit = 16000  # 高高报警限值
        self.low_limit = 9000  # 低报警限值
        self.low_low_limit = 7000  # 低低报警限值

        # 系统状态
        self.is_running = False
        self.system_mode = "AUTO"  # AUTO, MANUAL
        self.start_time = datetime.now()

        # 历史记录
        self.flow_history = []
        self.event_history = []
        self.switch_history = []
        self.max_history_length = 100

        # 初始化事件
        self._record_event("SYSTEM_INIT", "系统初始化，高低流量切换逻辑已加载")

    def update_flow_alarms(self):
        """更新报警状态（完全复现原始逻辑）"""
        # 高流量报警（来自1.py）
        self.FHL_SW_ALM = self.current_flow > self.high_limit
        self.FHL_SW_HHALM = self.current_flow > self.high_high_limit

        # 低流量报警（来自2.py）
        self.FLL_SW_ALM = self.current_flow < self.low_limit
        self.FLL_SW_LLALM = self.current_flow < self.low_low_limit

    def _record_flow_history(self):
        """记录流量历史"""
        record = {
            "timestamp": datetime.now().isoformat(),
            "flow": self.current_flow,
            "FHL_SW_ALM": self.FHL_SW_ALM,
            "FHL_SW_HHALM": self.FHL_SW_HHALM,
            "FLL_SW_ALM": self.FLL_SW_ALM,
            "FLL_SW_LLALM": self.FLL_SW_LLALM,
            "S_H_SW_EXE": self.S_H_SW_EXE,
            "S_L_SW_EXE": self.S_L_SW_EXE
        }
        self.flow_history.append(record)

        if len(self.flow_history) > self.max_history_length:
            self.flow_history = self.flow_history[-self.max_history_length:]

    def _record_event(self, event_type, message):
        """记录系统事件"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "type": event_type,
            "message": message,
            "flow": self.current_flow,
            "FHL_SW_ALM": self.FHL_SW_ALM,
            "FLL_SW_ALM": self.FLL_SW_ALM
        }
        self.event_history.append(event)

        if len(self.event_history) > 50:
            self.event_history = self.event_history[-50:]

    def _record_switch(self, switch_type, message):
        """记录切换事件"""
        switch = {
            "timestamp": datetime.now().isoformat(),
            "type": switch_type,
            "message": message,
            "flow": self.current_flow,
            "trigger_source": "AUTO" if self.system_mode == "AUTO" else "MANUAL"
        }
        self.switch_history.append(switch)

        if len(self.switch_history) > 20:
            self.switch_history = self.switch_history[-20:]

    # ========== 高流量切换逻辑（复现1.py）==========
    def check_high_alm_branch(self):
        """流量高报警支路逻辑（复现1.py的check_high_alm_branch）"""
        and_result = self.FHL_SW_ALM and self.FHL_SW_EN and self.FHL_SW_MZ

        if and_result:
            if self.ton14_start_H is None:
                self.ton14_start_H = time.time()
                self._record_event("HIGH_ALARM_TIMER_START", "高报警30秒定时器启动")

            if time.time() - self.ton14_start_H >= 30:
                return True
            else:
                return False
        else:
            self.ton14_start_H = None
            return False

    def check_high_high_alm_branch(self):
        """流量高高报警支路逻辑（复现1.py的check_high_high_alm_branch）"""
        and_result = self.FHL_SW_HHALM and self.FHL_SW_EN and self.FHL_SW_MZ

        if and_result:
            if self.ton12_start_H is None:
                self.ton12_start_H = time.time()
                self._record_event("HIGH_HIGH_ALARM_TIMER_START", "高高报警5秒定时器启动")

            if time.time() - self.ton12_start_H >= 5:
                return True
            else:
                return False
        else:
            self.ton12_start_H = None
            return False

    def check_high_manual_branch(self):
        """手动命令支路逻辑（复现1.py的check_manual_branch）"""
        sel_result = self.站控切换命令_H or self.中心切换命令_H
        return sel_result and self.FHL_SW_EN and self.FHL_SW_MZ

    def run_high_flow_logic(self):
        """执行高流量完整逻辑运算（复现1.py的run_logic）"""
        branch1 = self.check_high_alm_branch()
        branch2 = self.check_high_high_alm_branch()
        branch3 = self.check_high_manual_branch()

        or_result = branch1 or branch2 or branch3
        self.S_H_SW_EXE = (not self.last_or_result_H) and or_result
        self.last_or_result_H = or_result

        if self.S_H_SW_EXE:
            trigger_source = ""
            if branch1:
                trigger_source = "高报警持续30秒"
            elif branch2:
                trigger_source = "高高报警持续5秒"
            elif branch3:
                trigger_source = "手动命令"

            message = f"高流量切换执行: {trigger_source}"
            self._record_event("HIGH_FLOW_SWITCH", message)
            self._record_switch("HIGH_TO_LOW", message)

        return self.S_H_SW_EXE

    # ========== 低流量切换逻辑（复现2.py）==========
    def check_low_alm_branch(self):
        """流量低报警支路逻辑（复现2.py的check_low_alm_branch）"""
        and_result = self.FLL_SW_ALM and self.FLL_SW_EN and self.FLL_SW_MZ

        if and_result:
            if self.ton14_start_L is None:
                self.ton14_start_L = time.time()
                self._record_event("LOW_ALARM_TIMER_START", "低报警30秒定时器启动")

            if time.time() - self.ton14_start_L >= 30:
                return True
            else:
                return False
        else:
            self.ton14_start_L = None
            return False

    def check_low_low_alm_branch(self):
        """流量低低报警支路逻辑（复现2.py的check_low_low_alm_branch）"""
        and_result = self.FLL_SW_LLALM and self.FLL_SW_EN and self.FLL_SW_MZ

        if and_result:
            if self.ton12_start_L is None:
                self.ton12_start_L = time.time()
                self._record_event("LOW_LOW_ALARM_TIMER_START", "低低报警5秒定时器启动")

            if time.time() - self.ton12_start_L >= 5:
                return True
            else:
                return False
        else:
            self.ton12_start_L = None
            return False

    def check_low_manual_branch(self):
        """手动命令支路逻辑（复现2.py的check_manual_branch）"""
        sel_result = self.站控切换命令_L or self.中心切换命令_L
        return sel_result and self.FLL_SW_EN and self.FLL_SW_MZ

    def run_low_flow_logic(self):
        """执行低流量完整逻辑运算（复现2.py的run_logic）"""
        branch1 = self.check_low_alm_branch()
        branch2 = self.check_low_low_alm_branch()
        branch3 = self.check_low_manual_branch()

        or_result = branch1 or branch2 or branch3
        self.S_L_SW_EXE = (not self.last_or_result_L) and or_result
        self.last_or_result_L = or_result

        if self.S_L_SW_EXE:
            trigger_source = ""
            if branch1:
                trigger_source = "低报警持续30秒"
            elif branch2:
                trigger_source = "低低报警持续5秒"
            elif branch3:
                trigger_source = "手动命令"

            message = f"低流量切换执行: {trigger_source}"
            self._record_event("LOW_FLOW_SWITCH", message)
            self._record_switch("LOW_TO_HIGH", message)

        return self.S_L_SW_EXE

    # ========== 系统主逻辑 ==========
    def calculate_flow_change(self):
        """模拟流量变化"""
        if not self.is_running:
            return self.current_flow

        # 使用原始代码的波动逻辑
        if self.current_flow > self.high_limit:
            # 在高限以上，倾向于下降
            change = random.randint(-300, 100)
        elif self.current_flow < self.low_limit:
            # 在低限以下，倾向于上升
            change = random.randint(-100, 300)
        else:
            # 在正常范围内，随机波动
            change = random.randint(-200, 200)

        self.current_flow = max(0, min(20000, self.current_flow + change))
        self.update_flow_alarms()
        self._record_flow_history()

        return self.current_flow

    def run_auto_logic(self):
        """执行自动切换逻辑"""
        if self.system_mode != "AUTO" or not self.is_running:
            return {
                "switch_triggered": False,
                "message": "系统未运行或处于手动模式"
            }

        # 模拟流量变化
        self.calculate_flow_change()

        # 执行原始逻辑
        high_switch = self.run_high_flow_logic()
        low_switch = self.run_low_flow_logic()

        result = {
            "current_flow": self.current_flow,
            # 高流量报警状态
            "FHL_SW_ALM": self.FHL_SW_ALM,
            "FHL_SW_HHALM": self.FHL_SW_HHALM,
            "FHL_SW_EN": self.FHL_SW_EN,
            "FHL_SW_MZ": self.FHL_SW_MZ,
            "S_H_SW_EXE": self.S_H_SW_EXE,
            "high_timer_remaining": self._get_high_timer_remaining(),
            # 低流量报警状态
            "FLL_SW_ALM": self.FLL_SW_ALM,
            "FLL_SW_LLALM": self.FLL_SW_LLALM,
            "FLL_SW_EN": self.FLL_SW_EN,
            "FLL_SW_MZ": self.FLL_SW_MZ,
            "S_L_SW_EXE": self.S_L_SW_EXE,
            "low_timer_remaining": self._get_low_timer_remaining(),
            # 切换结果
            "switch_triggered": high_switch or low_switch,
            "high_switch": high_switch,
            "low_switch": low_switch
        }

        return result

    def _get_high_timer_remaining(self):
        """获取高流量定时器剩余时间"""
        remaining = {}
        if self.ton14_start_H is not None:
            remaining["high_alarm"] = max(0, 30 - (time.time() - self.ton14_start_H))
        if self.ton12_start_H is not None:
            remaining["high_high_alarm"] = max(0, 5 - (time.time() - self.ton12_start_H))
        return remaining

    def _get_low_timer_remaining(self):
        """获取低流量定时器剩余时间"""
        remaining = {}
        if self.ton14_start_L is not None:
            remaining["low_alarm"] = max(0, 30 - (time.time() - self.ton14_start_L))
        if self.ton12_start_L is not None:
            remaining["low_low_alarm"] = max(0, 5 - (time.time() - self.ton12_start_L))
        return remaining

    def manual_switch(self, switch_type, command_source="站控"):
        """手动切换（复现原始手动命令）"""
        if switch_type == "HIGH_TO_LOW":
            self.站控切换命令_H = (command_source == "站控")
            self.中心切换命令_H = (command_source == "中心")
            message = f"手动高流量切换命令({command_source})"
            result = self.run_high_flow_logic()
        else:
            self.站控切换命令_L = (command_source == "站控")
            self.中心切换命令_L = (command_source == "中心")
            message = f"手动低流量切换命令({command_source})"
            result = self.run_low_flow_logic()

        # 执行后重置命令
        if switch_type == "HIGH_TO_LOW":
            self.站控切换命令_H = False
            self.中心切换命令_H = False
        else:
            self.站控切换命令_L = False
            self.中心切换命令_L = False

        return {
            "success": True,
            "message": message,
            "switch_triggered": result,
            "timestamp": datetime.now().isoformat()
        }

    def update_enable_status(self, logic_type, enable, condition_met):
        """更新使能状态（复现FHL_SW_EN/FHL_SW_MZ）"""
        if logic_type == "HIGH":
            self.FHL_SW_EN = enable
            self.FHL_SW_MZ = condition_met
            status = "高流量"
        else:
            self.FLL_SW_EN = enable
            self.FLL_SW_MZ = condition_met
            status = "低流量"

        self._record_event("ENABLE_UPDATE", f"{status}逻辑使能状态更新: EN={enable}, MZ={condition_met}")
        return {"success": True, "message": f"{status}逻辑状态已更新"}

    def get_system_status(self):
        """获取系统完整状态"""
        return {
            # 系统状态
            "current_flow": self.current_flow,
            "is_running": self.is_running,
            "system_mode": self.system_mode,
            "uptime": (datetime.now() - self.start_time).total_seconds(),

            # 高流量逻辑状态（1.py）
            "FHL_SW_EN": self.FHL_SW_EN,
            "FHL_SW_MZ": self.FHL_SW_MZ,
            "FHL_SW_ALM": self.FHL_SW_ALM,
            "FHL_SW_HHALM": self.FHL_SW_HHALM,
            "S_H_SW_EXE": self.S_H_SW_EXE,
            "high_timer_remaining": self._get_high_timer_remaining(),
            "站控切换命令_H": self.站控切换命令_H,
            "中心切换命令_H": self.中心切换命令_H,

            # 低流量逻辑状态（2.py）
            "FLL_SW_EN": self.FLL_SW_EN,
            "FLL_SW_MZ": self.FLL_SW_MZ,
            "FLL_SW_ALM": self.FLL_SW_ALM,
            "FLL_SW_LLALM": self.FLL_SW_LLALM,
            "S_L_SW_EXE": self.S_L_SW_EXE,
            "low_timer_remaining": self._get_low_timer_remaining(),
            "站控切换命令_L": self.站控切换命令_L,
            "中心切换命令_L": self.中心切换命令_L,

            # 配置参数
            "high_limit": self.high_limit,
            "high_high_limit": self.high_high_limit,
            "low_limit": self.low_limit,
            "low_low_limit": self.low_low_limit,

            # 统计数据
            "flow_history_count": len(self.flow_history),
            "event_history_count": len(self.event_history),
            "switch_history_count": len(self.switch_history)
        }

    def run_scenario(self, scenario_name):
        """运行预设场景（复现原始场景）"""
        if scenario_name == "high_flow_scenario_1":
            # 场景1：流量达到14000后波动30秒触发
            self.current_flow = 14500
            message = "高流量场景1: 流量达到14000后随机波动30秒触发切换"
        elif scenario_name == "high_flow_scenario_2":
            # 场景2：30秒内触发高高报警
            self.current_flow = 16500
            message = "高流量场景2: 高高报警持续5秒触发切换"
        elif scenario_name == "low_flow_scenario_1":
            # 场景1：流量达到9000后波动30秒触发
            self.current_flow = 8500
            message = "低流量场景1: 流量达到9000后随机波动30秒触发切换"
        elif scenario_name == "low_flow_scenario_2":
            # 场景2：30秒内触发低低报警
            self.current_flow = 6500
            message = "低流量场景2: 低低报警持续5秒触发切换"
        else:
            self.current_flow = 12000
            message = "正常流量场景"

        self.update_flow_alarms()
        self._record_event("SCENARIO_LOADED", message)
        return {"success": True, "message": message}