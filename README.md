# 视频流开发 - 视觉大模型

> 案例6：通过 EasyDarwin + FFmpeg 模拟视频推流与拉流，结合视觉大模型进行实时处理

## 项目简介

本项目实现了一套完整的视频流处理与 AI 视觉分析方案，支持从 RTSP 流拉取视频帧，进行灰度处理、YOLO 目标检测、视觉大模型（Qwen2.5-VL-7B）分析，并将处理后的视频流重新推送到 RTSP 服务器。

## 功能模式

| 模式 | 功能 | 说明 |
|------|------|------|
| 1 | 视频流灰度处理 | 从 RTSP 拉流，灰度处理后推流输出 |
| 2 | YOLO 目标检测 | 对视频流进行实时目标检测并标注 |
| 3 | 视觉大模型图片分析 | 使用 Qwen2.5-VL-7B 分析图片内容 |
| 4 | 实时视频流+视觉大模型整合 | 视频流 + 视觉大模型实时分析（可叠加 YOLO） |
| 5 | FFmpeg 推流命令参考 | 显示常用 FFmpeg 推流/拉流命令 |

## 项目结构

```
d:\moxing\
├── video_stream_vision/          # 核心代码目录
│   ├── main.py                   # 主程序入口（交互式菜单）
│   ├── config.py                 # 配置管理（读取 config.ini）
│   ├── rtsp_gray.py              # RTSP 视频流灰度处理与推流
│   ├── yolo_detect.py            # YOLO 目标检测
│   ├── vision_model.py           # 视觉大模型（Qwen2.5-VL-7B）调用
│   ├── realtime_vision.py        # 实时视频流 + 视觉大模型整合
│   ├── yolo11n.pt                # YOLO 预训练模型
│   ├── requirements.txt         # Python 依赖
│   └── __init__.py
├── EasyDarwin-win-v8.3.1-*/      # EasyDarwin RTSP 流媒体服务器
│   ├── EasyDarwin.exe            # 服务器主程序
│   ├── start.bat / stop.bat      # 启动/停止脚本
│   ├── configs/config.toml       # 服务器配置
│   └── web/                      # Web 管理界面
├── VLC/                           # VLC 播放器（用于播放 RTSP 流）
├── 1.mp4                          # 示例视频文件
└── 2.py                           # 独立脚本示例（YOLO + 灰度推流）
```

## 环境要求

- **操作系统**：Windows
- **Python**：3.8+
- **FFmpeg**：需添加到系统 PATH
- **EasyDarwin**：v8.3.1（已包含在项目中）

## 快速开始

### 1. 安装 Python 依赖

```bash
cd video_stream_vision
pip install -r requirements.txt
```

依赖包括：
- `opencv-python` - 视频读写与图像处理
- `numpy` - 数值计算
- `ultralytics` - YOLO 目标检测框架
- `openai` - 视觉大模型 API 调用（兼容 SiliconFlow）
- `langchain-community` / `langchain-core` - LangChain 调用方式（可选）
- `Pillow` - 图像格式转换

### 2. 启动 EasyDarwin 流媒体服务器

```bash
cd EasyDarwin-win-v8.3.1-202501201535
start.bat
```

启动后：
- RTSP 服务端口：`25544`
- Web 管理界面：`http://127.0.0.1:10086`
- 默认账号密码：`admin@admin`

### 3. 推送视频流到 EasyDarwin

使用 FFmpeg 将本地视频推送到 RTSP 服务器：

```bash
ffmpeg -re -stream_loop -1 -i 1.mp4 -c copy -f rtsp rtsp://127.0.0.1:25544/input
```

### 4. 运行主程序

```bash
cd video_stream_vision
python main.py
```

按提示选择功能模式即可。

## 配置说明

项目通过 `config.ini` 进行配置管理，支持以下配置项：

### RTSP 配置

```ini
[rtsp]
input_url = rtsp://127.0.0.1:25544/input
output_url = rtsp://127.0.0.1:25544/output
```

### 视频参数

```ini
[video]
width = 1280
height = 720
fps = 25
```

### FFmpeg 编码配置

```ini
[ffmpeg]
codec = libx264
preset = ultrafast
tune = zerolatency
crf = 28
threads = 4
```

### YOLO 配置

```ini
[yolo]
model_path = yolov8n.pt
conf_threshold = 0.5
iou_threshold = 0.45
```

### 视觉大模型配置

```ini
[vision_model]
api_key = your_api_key_here
base_url = https://api.siliconflow.cn/v1
model_name = Pro/Qwen/Qwen2.5-VL-7B-Instruct
temperature = 0.7
max_tokens = 1024
```

### 实时处理配置

```ini
[realtime]
frame_interval = 30
default_question = 请描述这张图片中的内容。
```

## 常用 FFmpeg 命令

### 推送本地视频到 RTSP 服务器

```bash
ffmpeg -re -stream_loop -1 -i 1.mp4 -c copy -f rtsp rtsp://127.0.0.1:25544/input
```

### 使用摄像头推流

```bash
ffmpeg -f dshow -i video="USB Camera" -vcodec libx264 -preset ultrafast -tune zerolatency -f rtsp rtsp://127.0.0.1:25544/input
```

### 拉取 RTSP 流并保存为文件

```bash
ffmpeg -i rtsp://127.0.0.1:25544/input -c copy output.mp4
```

### 使用 VLC 播放 RTSP 流

打开 VLC → 媒体 → 打开网络串流 → 输入：`rtsp://127.0.0.1:25544/input`

## 模块说明

| 模块 | 类/函数 | 说明 |
|------|---------|------|
| `config.py` | `Config` / `get_config()` | 统一配置管理，从 config.ini 读取参数 |
| `rtsp_gray.py` | `RTSPGrayProcessor` | RTSP 流灰度处理，通过 FFmpeg 子进程推流 |
| `yolo_detect.py` | `YOLODetector` | YOLO 目标检测，支持视频流/图片/摄像头 |
| `vision_model.py` | `VisionModelClient` | 视觉大模型 API 调用，支持 OpenAI 和 LangChain 两种方式 |
| `realtime_vision.py` | `RealtimeVisionProcessor` | 实时视频流 + 视觉大模型整合，支持异步分析 |

## 注意事项

- 使用视觉大模型功能前，需在 `config.ini` 中配置有效的 API Key
- 确保 FFmpeg 已安装并添加到系统 PATH
- EasyDarwin 必须先启动，再进行推流操作
- 实时模式下，视觉大模型分析为异步执行，不会阻塞视频流
