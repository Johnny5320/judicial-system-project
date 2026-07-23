"""
安置帮教智能台账系统 — 桌面启动器
双击即可启动服务并自动打开浏览器
"""
import sys
import os
import webbrowser
import time
import threading
import socket

# 确定基础路径（PyInstaller 打包后的临时目录或源码目录）
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    DATA_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = BASE_DIR

# 设置工作目录
backend_dir = os.path.join(BASE_DIR, 'judicial-system', 'backend')
if os.path.exists(backend_dir):
    os.chdir(backend_dir)

# 数据目录（exe 旁边，不在临时目录里）
DATA_DB = os.path.join(DATA_DIR, 'data.db')
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
ENV_FILE = os.path.join(DATA_DIR, '.env')

# 设置环境变量
os.environ['DATABASE_URL'] = f'sqlite:///{DATA_DB}'
os.environ['UPLOAD_DIR'] = UPLOAD_DIR
os.environ['DEBUG'] = 'false'

# 创建必要目录
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 创建 .env（如果不存在）
if not os.path.exists(ENV_FILE):
    with open(ENV_FILE, 'w', encoding='utf-8') as f:
        f.write(f'DATABASE_URL=sqlite:///{DATA_DB}\n')
        f.write(f'UPLOAD_DIR={UPLOAD_DIR}\n')
        f.write('DEBUG=false\n')
        f.write('SECRET_KEY=please-change-this-key-in-production\n')
        f.write('ACCESS_TOKEN_EXPIRE_MINUTES=120\n')
        f.write('REFRESH_TOKEN_EXPIRE_DAYS=7\n')
        f.write('MAX_FILE_SIZE_MB=10\n')

# 复制前端文件到数据目录（如果需要）
frontend_src = os.path.join(BASE_DIR, 'judicial-system', 'frontend')
frontend_dst = os.path.join(DATA_DIR, 'judicial-system', 'frontend')
if os.path.exists(frontend_src) and not os.path.exists(frontend_dst):
    import shutil
    shutil.copytree(frontend_src, frontend_dst)


def find_free_port(default=8000):
    """检查端口是否可用"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(('0.0.0.0', default))
        sock.close()
        return default
    except OSError:
        return default + 1


def open_browser(port):
    """延迟打开浏览器"""
    time.sleep(2)
    url = f'http://localhost:{port}'
    print(f'\n  正在打开浏览器: {url}')
    webbrowser.open(url)


def main():
    port = find_free_port()

    print()
    print('=' * 50)
    print('  安置帮教智能台账系统')
    print('=' * 50)
    print()
    print(f'  服务地址: http://localhost:{port}')
    print(f'  默认账号: admin / admin123')
    print(f'  数据目录: {DATA_DIR}')
    print()
    print('  关闭此窗口将停止服务')
    print('=' * 50)
    print()

    # 在后台线程打开浏览器
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    # 启动 FastAPI
    import uvicorn
    uvicorn.run(
        'app.main:app',
        host='0.0.0.0',
        port=port,
        log_level='info',
        access_log=False,
    )


if __name__ == '__main__':
    main()
