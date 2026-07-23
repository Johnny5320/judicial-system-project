"""
安置帮教智能台账系统 — 桌面启动器 v2
"""
import sys
import os
import webbrowser
import time
import threading
import socket

# ========== 路径处理 ==========
if getattr(sys, 'frozen', False):
    # PyInstaller 打包后
    BUNDLE_DIR = sys._MEIPASS
    EXE_DIR = os.path.dirname(sys.executable)
else:
    # 源码运行
    BUNDLE_DIR = os.path.dirname(os.path.abspath(__file__))
    EXE_DIR = BUNDLE_DIR

# 后端代码在 bundle 里
BACKEND_DIR = os.path.join(BUNDLE_DIR, 'judicial-system', 'backend')
# 数据文件在 exe 旁边
DATA_DIR = EXE_DIR

# 切换到后端目录
os.chdir(BACKEND_DIR)

# 把后端目录加入 Python 路径
sys.path.insert(0, BACKEND_DIR)

# ========== 数据目录配置 ==========
DB_PATH = os.path.join(DATA_DIR, 'data.db')
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
ENV_PATH = os.path.join(DATA_DIR, '.env')

os.makedirs(UPLOAD_DIR, exist_ok=True)

# 设置环境变量（覆盖 config.py 的默认值）
os.environ['DATABASE_URL'] = f'sqlite:///{DB_PATH}'.replace('\\', '/')
os.environ['UPLOAD_DIR'] = UPLOAD_DIR.replace('\\', '/')
os.environ['DEBUG'] = 'false'

# 创建 .env
if not os.path.exists(ENV_PATH):
    with open(ENV_PATH, 'w', encoding='utf-8') as f:
        f.write(f"DATABASE_URL=sqlite:///{DB_PATH}\n".replace('\\', '/'))
        f.write(f"UPLOAD_DIR={UPLOAD_DIR}\n".replace('\\', '/'))
        f.write("DEBUG=false\n")
        f.write("SECRET_KEY=change-this-to-a-random-string-in-production\n")
        f.write("ACCESS_TOKEN_EXPIRE_MINUTES=120\n")
        f.write("REFRESH_TOKEN_EXPIRE_DAYS=7\n")
        f.write("MAX_FILE_SIZE_MB=10\n")


def find_port(default=8000):
    for port in range(default, default + 10):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.bind(('0.0.0.0', port))
            s.close()
            return port
        except OSError:
            continue
    return default


def open_browser(port):
    time.sleep(3)
    webbrowser.open(f'http://localhost:{port}')


def main():
    port = find_port()

    print()
    print('=' * 50)
    print('  安置帮教智能台账系统')
    print('=' * 50)
    print(f'  地址: http://localhost:{port}')
    print(f'  账号: admin / admin123')
    print(f'  数据: {DATA_DIR}')
    print(f'  关闭窗口 = 停止服务')
    print('=' * 50)
    print()

    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    import uvicorn
    uvicorn.run(
        'app.main:app',
        host='0.0.0.0',
        port=port,
        log_level='warning',
        access_log=False,
    )


if __name__ == '__main__':
    main()
