# backend/config.py
import os


class Config:
    """应用配置"""
    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'

    # 系统配置
    DEFAULT_HIGH_LIMIT = 14000
    DEFAULT_LOW_LIMIT = 9000
    DEFAULT_HIGH_HIGH_LIMIT = 16000
    DEFAULT_LOW_LOW_LIMIT = 7000

    # 模拟配置
    SIMULATION_INTERVAL = 1.0  # 秒
    MAX_HISTORY_RECORDS = 100