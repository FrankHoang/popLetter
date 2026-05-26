# popLetter 项目文档

## 项目概述

**项目名称**: popLetter
**项目描述**: 当用户在键盘上输入时，对应字符会从屏幕底部抛出并自由下落的动画效果
**参考项目**: C:\Users\huangyf\AppData\Local\Programs\BongoCat

## 需求描述

1. **全局键盘捕获**: 捕获所有键盘输入（包括数字键盘），无论用户在哪个应用程序中打字
2. **透明覆盖窗口**: 创建始终在最前端的透明窗口，覆盖整个桌面
3. **字符下落动画**: 
   - 字符从屏幕底部向上抛出
   - 受到重力影响自然下落
   - 随机颜色、大小、旋转
4. **视觉效果**: 色域跨度大的随机颜色、粗体 Consolas 字体

## 技术栈

- **语言**: Python 3
- **GUI框架**: tkinter（Python 内置，透明窗口 + 画布动画）
- **键盘监听**: pynput（全局键盘捕获，不阻塞键盘输入）
- **依赖库**: pynput>=1.7.6

## 项目结构

```
popLetter/
├── main.py           # 主程序入口
├── requirements.txt  # 依赖列表
├── PROJECT_INFO.md   # 项目信息文档
└── SPEC.md          # 规范文档
```

## 核心类

### FallingChar
下落字符类，包含物理属性：
- `char`: 字符内容
- `x`, `y`: 位置坐标
- `velocity_y`: Y轴速度（初始 -1000~-1500，向上抛出）
- `font_size`: 字体大小（36~72随机）
- `color`: RGB颜色（30~255全色域随机）
- `angle`: 旋转角度
- `angle_speed`: 旋转速度
- `GRAVITY = 980.0`: 重力加速度 pixels/s²

### PopLetterApp
主应用类：
- tkinter 透明窗口（`-transparentcolor 'magenta'` 实现透明）
- pynput 全局键盘监听（`keyboard.Listener`）
- `NUMPAD_MAP`: 数字键盘按键映射
- `_on_key_press`: 键盘回调，支持主键盘和数字键盘
- `_add_char`: 添加新字符到动画
- `_update`: 动画更新循环（~60FPS）
- `_quit`: 退出程序

## 调试记录

### 历史问题: win32api 方案（已废弃）

最初使用 win32api (win32gui + win32con + win32api) 实现透明窗口和键盘钩子，遇到多个兼容性问题：

1. **lParam 类型错误**: `TypeError: unsupported operand type(s) for &: 'LP_c_void_p' and 'int'`
   - 原因: WH_KEYBOARD_LL 钩子的 lParam 是 KBDLLHOOKSTRUCT 结构体指针
2. **消息循环退出**: 程序启动后很快退出
3. **键盘锁死**: win32api 键盘钩子消费了键盘消息
4. **WS_EX_TRANSPARENT 导致退出**: 设置该标志后 tkinter mainloop 退出

### 最终方案: tkinter + pynput

彻底重写为 tkinter + pynput 方案，避免了所有 win32api 兼容性问题：
- tkinter 自带消息循环，稳定可靠
- pynput 不阻塞键盘输入，不会锁死键盘
- tkinter `-transparentcolor` 实现透明效果
- 代码量从 400+ 行精简到 170 行

## 运行方式

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行程序
python main.py
```

## 使用说明

- 运行程序后，屏幕会覆盖一层透明窗口
- 当在任何应用中按下键盘时，对应字符会从屏幕底部弹出并下落
- 支持主键盘和数字键盘输入
- 按 `Ctrl+C` 退出程序

## 依赖

```
pynput>=1.7.6
```

## 注意事项

1. 需要 Windows 操作系统
2. tkinter 为 Python 内置库，无需额外安装
3. 透明效果使用 tkinter `-transparentcolor` 属性，品红色背景被透明化
