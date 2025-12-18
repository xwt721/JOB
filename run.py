# run.py - 一键启动脚本
import os
import sys
import subprocess
import time


def check_dependencies():
    """检查并安装依赖"""
    try:
        import flask
        print("✓ Flask已安装")
        return True
    except ImportError:
        print("正在安装Flask...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
            print("✓ Flask安装成功")
            return True
        except:
            print("✗ Flask安装失败")
            return False


def setup_project_structure():
    """创建项目结构"""
    directories = ['backend', 'frontend']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ 创建目录: {directory}")

    # 检查关键文件是否存在
    required_files = {
        'backend/app.py': None,
        'backend/flow_logic.py': None,
        'backend/requirements.txt': "Flask>=2.0.0",
        'frontend/dashboard.html': None
    }

    all_files_exist = True
    for file_path, content in required_files.items():
        if not os.path.exists(file_path):
            print(f"✗ 缺少文件: {file_path}")
            all_files_exist = False

    return all_files_exist


def main():
    print("=" * 60)
    print("智能流量切换控制系统 - 一键启动")
    print("=" * 60)

    # 检查依赖
    if not check_dependencies():
        print("\n请手动安装依赖: pip install flask")
        input("按Enter键退出...")
        return

    # 检查项目结构
    print("\n检查项目结构...")
    if not setup_project_structure():
        print("\n请确保所有必需文件已创建:")
        print("1. backend/app.py")
        print("2. backend/flow_logic.py")
        print("3. backend/requirements.txt")
        print("4. frontend/dashboard.html")
        print("\n文件内容请参考之前的说明")
        input("按Enter键退出...")
        return

    print("\n✓ 所有检查通过!")
    print("\n启动选项:")
    print("1. 启动后端服务")
    print("2. 退出")

    choice = input("\n请选择 (1-2): ").strip()

    if choice == '1':
        print("\n正在启动后端服务...")
        print("访问地址: http://localhost:5000")
        print("按 Ctrl+C 停止服务")
        print("-" * 60)

        try:
            # 切换到backend目录
            os.chdir('backend')
            # 启动Flask应用
            os.system(f'{sys.executable} app.py')
        except KeyboardInterrupt:
            print("\n服务已停止")
        except Exception as e:
            print(f"启动失败: {e}")
    else:
        print("已退出")


if __name__ == "__main__":
    main()