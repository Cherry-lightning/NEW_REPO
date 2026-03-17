# 俄罗斯方块 (Tetris)

Python + Pygame 实现的俄罗斯方块小游戏。

## 环境与运行

1. 进入项目目录并激活虚拟环境：
   ```bash
   cd "/Users/puff/test/demo/新文件_AI创建"
   source venv/bin/activate
   ```

2. 若尚未安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 运行游戏：
   ```bash
   python tetris.py
   ```

## 操作说明

| 按键 | 功能     |
|------|----------|
| ←    | 左移     |
| →    | 右移     |
| ↓    | 软下落   |
| ↑    | 旋转     |
| 空格 | 硬下落   |
| R    | 游戏结束后重新开始 |

## 文件说明

- `tetris.py` - 游戏主程序
- `requirements.txt` - 依赖（pygame）
- `venv/` - Python 虚拟环境目录
