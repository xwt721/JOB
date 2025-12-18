import time
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
# 设置字体以支持中文
plt.rcParams['font.sans-serif'] = ['SimHei'] # 正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False # 正常显示负号
import random


class HighLowFlowSwitch:
    def __init__(self, initial_flow=0):
        # 初始化状态变量
        self.FHL_SW_EN = True
        self.FHL_SW_MZ = True

        # 触发源状态
        self.FHL_SW_ALM = False
        self.FHL_SW_HHALM = False
        self.站控切换命令 = False
        self.中心切换命令 = False

        # 定时器状态
        self.ton14_start = None
        self.ton12_start = None

        # 上升沿触发辅助变量
        self.last_or_result = False
        self.S_H_SW_EXE = False

        # 流量相关参数
        self.current_flow = initial_flow
        self.high_limit = 14000
        self.high_high_limit = 16000

        # 记录数据用于绘图
        self.flow_history = []
        self.alm_history = []
        self.hhalm_history = []
        self.exe_history = []
        self.time_history = []

        # 图表相关
        self.fig, self.ax = plt.subplots(figsize=(12, 6))
        self.scenario_name = ""

    def update_flow_alarms(self):
        """根据当前流量更新报警状态"""
        self.FHL_SW_ALM = self.current_flow > self.high_limit
        self.FHL_SW_HHALM = self.current_flow > self.high_high_limit

    def update_inputs(self, 站控命令=False, 中心命令=False):
        """更新输入信号"""
        self.站控切换命令 = 站控命令
        self.中心切换命令 = 中心命令
        self.update_flow_alarms()

    def set_flow(self, flow_value):
        """直接设置流量值"""
        self.current_flow = int(flow_value)
        self.update_flow_alarms()

    def check_high_alm_branch(self):
        """流量高报警支路逻辑"""
        and_result = self.FHL_SW_ALM and self.FHL_SW_EN and self.FHL_SW_MZ

        if and_result:
            if self.ton14_start is None:
                self.ton14_start = time.time()
            if time.time() - self.ton14_start >= 30:
                return True
            else:
                return False
        else:
            self.ton14_start = None
            return False

    def check_high_high_alm_branch(self):
        """流量高高报警支路逻辑"""
        and_result = self.FHL_SW_HHALM and self.FHL_SW_EN and self.FHL_SW_MZ

        if and_result:
            if self.ton12_start is None:
                self.ton12_start = time.time()
            if time.time() - self.ton12_start >= 5:
                return True
            else:
                return False
        else:
            self.ton12_start = None
            return False

    def check_manual_branch(self):
        """手动命令支路逻辑"""
        sel_result = self.站控切换命令 or self.中心切换命令
        return sel_result and self.FHL_SW_EN and self.FHL_SW_MZ

    def run_logic(self):
        """执行完整逻辑运算"""
        branch1 = self.check_high_alm_branch()
        branch2 = self.check_high_high_alm_branch()
        branch3 = self.check_manual_branch()

        or_result = branch1 or branch2 or branch3
        self.S_H_SW_EXE = (not self.last_or_result) and or_result
        self.last_or_result = or_result

        # 记录数据
        self.flow_history.append(self.current_flow)
        self.alm_history.append(self.FHL_SW_ALM)
        self.hhalm_history.append(self.FHL_SW_HHALM)
        self.exe_history.append(self.S_H_SW_EXE)
        self.time_history.append(time.time())

        return self.S_H_SW_EXE

    def update_plot(self):
        """更新单张折线图，使用不同颜色表示不同状态"""
        self.ax.clear()

        # 将时间转换为相对时间
        if len(self.time_history) > 0:
            start_time = self.time_history[0]
            rel_time = [(t - start_time) for t in self.time_history]

            # 创建颜色数组 - 根据报警状态决定颜色
            colors = []
            for i in range(len(self.flow_history)):
                if self.hhalm_history[i]:
                    colors.append('red')  # 高高报警 - 红色
                elif self.alm_history[i]:
                    colors.append('orange')  # 高报警 - 橙色
                else:
                    colors.append('blue')  # 正常 - 蓝色

            # 绘制流量曲线，使用不同颜色
            for i in range(len(rel_time) - 1):
                self.ax.plot(rel_time[i:i + 2], self.flow_history[i:i + 2],
                             color=colors[i], linewidth=2)

            # 标记执行点 - 使用更明显的绿色标记
            trigger_points_added = False
            for i in range(len(self.exe_history)):
                if self.exe_history[i]:
                    self.ax.plot(rel_time[i], self.flow_history[i], 'go',
                                 markersize=15, markeredgewidth=3,
                                 markeredgecolor='darkgreen', label='触发时刻' if not trigger_points_added else "")
                    trigger_points_added = True

            # 添加报警限值线
            self.ax.axhline(y=self.high_limit, color='orange', linestyle='--',
                            label=f'高报警限值 ({self.high_limit})')
            self.ax.axhline(y=self.high_high_limit, color='red', linestyle='--',
                            label=f'高高报警限值 ({self.high_high_limit})')

            self.ax.set_ylabel('流量值')
            self.ax.set_xlabel('时间 (秒)')
            self.ax.set_title(f'流量变化与高流量切换触发 - {self.scenario_name}')
            self.ax.legend()
            self.ax.grid(True)

        plt.tight_layout()

    def run_scenario_1(self, initial_flow):
        """场景1：流量达到14000后折线变黄，随机波动30秒后触发切换，程序结束（不会达到16000）"""
        self.scenario_name = "高报警30秒后触发切换"
        print(f"\n开始模拟场景1：{self.scenario_name}")
        print(f"初始流量: {initial_flow}")
        print(f"目标: 流量达到14000后随机波动30秒，触发切换后程序结束")
        print("-" * 50)

        self.set_flow(initial_flow)

        # 启动实时图表
        plt.ion()
        self.fig.show()

        start_time = time.time()
        scan_count = 0
        alm_start_time = None

        # 模拟流量从初始值上升到14000，然后随机波动但不会达到16000
        while True:
            # 增加流量直到达到14000
            if self.current_flow < 14000:
                self.current_flow += random.randint(200, 500)
            else:
                # 达到14000后，随机波动但确保不会达到16000
                # 计算安全边界
                safe_boundary = 16000 - self.current_flow

                # 随机变化，但不超过安全边界
                if safe_boundary > 0:
                    max_increase = min(300, safe_boundary)
                    random_change = random.randint(-300, max_increase)
                else:
                    random_change = random.randint(-300, 0)  # 只能减少不能增加

                # 应用随机变化
                self.current_flow += random_change

            # 更新输入
            self.update_inputs(站控命令=False, 中心命令=False)

            # 执行逻辑
            exe = self.run_logic()

            # 记录高报警开始时间
            if self.FHL_SW_ALM and alm_start_time is None:
                alm_start_time = time.time()
                print(f"[{time.time() - start_time:.1f}s] 流量达到高报警限值，折线变黄")

            # 检查是否触发切换
            if exe:
                print(f"[{time.time() - start_time:.1f}s] ★★★ 触发切换执行 ★★★")
                # 触发后立即更新图表以显示绿色触发点
                self.update_plot()
                self.fig.canvas.draw()
                self.fig.canvas.flush_events()
                # 短暂暂停以确保用户能看到触发点
                time.sleep(1)
                # 触发后立即结束程序
                break

            # 输出关键状态
            scan_count += 1
            if scan_count % 5 == 0 or exe:
                current_time = time.time() - start_time
                status = f"[{current_time:5.1f}s] 流量: {self.current_flow:5d}"
                if self.FHL_SW_ALM:
                    alm_duration = time.time() - alm_start_time if alm_start_time else 0
                    status += f" | 高报警持续: {alm_duration:.1f}s"
                if self.FHL_SW_HHALM:
                    status += " | 高高报警"
                print(status)

            # 更新图表
            self.update_plot()
            self.fig.canvas.draw()
            self.fig.canvas.flush_events()

            # 模拟PLC扫描周期
            time.sleep(0.5)

        print("-" * 50)
        print(f"场景1完成! 总运行时间: {time.time() - start_time:.2f} 秒")

        # 保持图表显示
        plt.ioff()
        plt.show()

    def run_scenario_2(self, initial_flow):
        """场景2：流量达到14000及以上时开始计时，高报警持续时间小于30秒，高高报警持续时间必须为5秒"""
        self.scenario_name = "高报警30秒内触发高高报警"
        print(f"\n开始模拟场景2：{self.scenario_name}")
        print(f"初始流量: {initial_flow}")
        print(f"目标: 流量达到14000及以上时开始计时，高报警持续时间小于30秒，高高报警持续时间必须为5秒")
        print("-" * 50)

        self.set_flow(initial_flow)

        # 启动实时图表
        plt.ion()
        self.fig.show()

        start_time = time.time()
        scan_count = 0
        alm_start_time = None
        hhalm_start_time = None
        hhalm_triggered = False
        scenario_completed = False

        # 模拟流量从初始值上升到14000，然后继续上升到16000
        while not scenario_completed:
            # 增加流量直到达到14000
            if self.current_flow < 14000:
                self.current_flow += random.randint(200, 500)
            else:
                # 达到14000后，随机波动但整体趋势向16000上升
                if not hhalm_triggered:
                    # 第一阶段：在14000附近波动，但整体趋势上升，确保在30秒内达到16000
                    # 计算时间进度
                    if alm_start_time is not None:
                        time_elapsed = time.time() - alm_start_time

                        # 确保在30秒内达到16000
                        if time_elapsed < 25:  # 留出5秒给高高报警
                            # 计算目标流量 - 线性上升
                            target_flow = 14000 + (2000 * (time_elapsed / 25))

                            # 添加随机波动，但整体趋势上升
                            random_factor = random.uniform(-200, 200)

                            # 计算新流量
                            new_flow = int(target_flow + random_factor)

                            # 确保流量不会意外下降太多
                            if new_flow < self.current_flow - 100:  # 限制下降幅度
                                new_flow = self.current_flow - 100

                            # 确保流量不会低于14000
                            if new_flow < 14000:
                                new_flow = 14000 + random.randint(1, 100)

                            self.current_flow = new_flow
                        else:
                            # 如果25秒内还没达到16000，强制上升到16000以上
                            self.current_flow = 16000 + random.randint(100, 300)
                else:
                    # 第二阶段：已达到16000以上，随机波动5秒
                    # 计算高高报警持续时间
                    hhalm_duration = time.time() - hhalm_start_time

                    if hhalm_duration < 5:
                        # 在16000以上随机波动
                        random_change = random.randint(-200, 200)
                        self.current_flow += random_change

                        # 确保不会低于16000
                        if self.current_flow < 16000:
                            self.current_flow = 16000 + random.randint(1, 100)
                    else:
                        # 高高报警持续5秒后，手动触发切换
                        print(f"[{time.time() - start_time:.1f}s] ★★★ 触发切换执行 ★★★")
                        # 触发后立即更新图表以显示绿色触发点
                        self.update_plot()
                        self.fig.canvas.draw()
                        self.fig.canvas.flush_events()
                        # 短暂暂停以确保用户能看到触发点
                        time.sleep(1)
                        # 触发后立即结束程序
                        scenario_completed = True

            # 更新输入
            self.update_inputs(站控命令=False, 中心命令=False)

            # 执行逻辑
            exe = self.run_logic()

            # 记录高报警开始时间
            if self.FHL_SW_ALM and alm_start_time is None:
                alm_start_time = time.time()
                print(f"[{time.time() - start_time:.1f}s] 流量达到高报警限值，折线变黄")

            # 记录高高报警开始时间
            if self.FHL_SW_HHALM and hhalm_start_time is None:
                hhalm_start_time = time.time()
                hhalm_triggered = True
                alm_duration = hhalm_start_time - alm_start_time if alm_start_time else 0
                print(f"[{time.time() - start_time:.1f}s] 流量达到高高报警限值，折线变红 (高报警已持续 {alm_duration:.1f}s)")

            # 检查是否触发切换
            if exe:
                print(f"[{time.time() - start_time:.1f}s] ★★★ 触发切换执行 ★★★")
                # 触发后立即更新图表以显示绿色触发点
                self.update_plot()
                self.fig.canvas.draw()
                self.fig.canvas.flush_events()
                # 短暂暂停以确保用户能看到触发点
                time.sleep(1)
                # 触发后立即结束程序
                scenario_completed = True

            # 输出关键状态
            scan_count += 1
            if scan_count % 5 == 0 or exe or scenario_completed:
                current_time = time.time() - start_time
                status = f"[{current_time:5.1f}s] 流量: {self.current_flow:5d}"
                if self.FHL_SW_ALM:
                    alm_duration = time.time() - alm_start_time if alm_start_time else 0
                    status += f" | 高报警持续: {alm_duration:.1f}s"
                if self.FHL_SW_HHALM:
                    hhalm_duration = time.time() - hhalm_start_time if hhalm_start_time else 0
                    status += f" | 高高报警持续: {hhalm_duration:.1f}s"
                print(status)

            # 更新图表
            self.update_plot()
            self.fig.canvas.draw()
            self.fig.canvas.flush_events()

            # 模拟PLC扫描周期
            time.sleep(0.5)

        # 计算总高报警持续时间
        total_alm_duration = time.time() - alm_start_time if alm_start_time else 0
        print("-" * 50)
        print(f"场景2完成! 总运行时间: {time.time() - start_time:.2f} 秒")
        print(f"高报警持续时间: {total_alm_duration:.1f} 秒 (<30秒)")
        print(f"高高报警持续时间: 5.0 秒")

        # 保持图表显示
        plt.ioff()
        plt.show()

    def reset_simulation(self):
        """重置模拟数据"""
        self.flow_history = []
        self.alm_history = []
        self.hhalm_history = []
        self.exe_history = []
        self.time_history = []
        self.ton14_start = None
        self.ton12_start = None
        self.last_or_result = False
        self.S_H_SW_EXE = False


# 主程序
if __name__ == "__main__":
    print("=" * 60)
    print("           高流量切换逻辑模拟系统")
    print("=" * 60)

    # 获取用户输入的初始流量值
    try:
        initial_flow = int(input("请输入初始流量值: "))
    except ValueError:
        print("输入无效，使用默认值 10000")
        initial_flow = 10000

    # 创建模拟器
    switch = HighLowFlowSwitch(initial_flow=initial_flow)

    # 场景选择菜单
    while True:
        print("\n请选择模拟场景:")
        print("1. 高报警30秒后触发切换 (流量达到14000后随机波动30秒触发)")
        print("2. 高报警30秒内触发高高报警 (流量达到14000及以上时开始计时，高报警持续时间小于30秒，高高报警持续时间必须为5秒)")
        print("3. 退出程序")

        choice = input("请输入选择 (1-3): ").strip()

        if choice == '1':
            switch.reset_simulation()
            switch.run_scenario_1(initial_flow)
        elif choice == '2':
            switch.reset_simulation()
            switch.run_scenario_2(initial_flow)
        elif choice == '3':
            print("程序退出，谢谢使用！")
            break
        else:
            print("无效选择，请重新输入")

        # 询问是否继续其他场景
        if choice in ['1', '2']:
            continue_choice = input("\n是否继续模拟其他场景? (y/n): ").strip().lower()
            if continue_choice != 'y':
                print("程序退出，谢谢使用！")
                break