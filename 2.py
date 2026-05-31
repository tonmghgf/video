import cv2
import subprocess
import numpy as np
from ultralytics import YOLO  # YOLOv8/v9/v10 通用

# ===================== 配置项 =====================
# 输入RTSP流
rtsp_input_url = "rtsp://127.0.0.1:25544/input"
# 输出RTSP流
rtsp_output_url = "rtsp://127.0.0.1:25544/output"

# YOLO模型路径（自己改成你的模型名）
MODEL_PATH = r"D:\moxing\video_stream_vision\yolo11n.pt"  # 可以换成 yolov9t.pt / your_model.onnx
# ==================================================

# 1. 加载YOLO模型
print("🔽 加载YOLO模型...")
model = YOLO(MODEL_PATH)
print("✅ YOLO模型加载完成")

# 2. 打开视频流
cap = cv2.VideoCapture(rtsp_input_url)
if not cap.isOpened():
    print(f"❌ 无法打开视频流：{rtsp_input_url}")
    exit()

# 自动获取分辨率、帧率
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS)) or 25

print(f"✅ 视频信息：{width}x{height} | {fps}fps")

# 3. FFmpeg推流命令（灰度图 + 低延迟）
ffmpeg_cmd = [
    'ffmpeg',
    '-y',
    '-f', 'rawvideo',
    '-pix_fmt', 'gray',
    '-s', f'{width}x{height}',
    '-r', str(fps),
    '-i', '-',
    '-c:v', 'libx264',
    '-preset', 'ultrafast',
    '-tune', 'zerolatency',
    '-crf', '28',
    '-max_delay', '0',
    '-flush_packets', '1',
    '-rtsp_transport', 'tcp',
    '-f', 'rtsp',
    rtsp_output_url
]

# 启动FFmpeg
process = subprocess.Popen(
    ffmpeg_cmd,
    stdin=subprocess.PIPE,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

print("🚀 推流开始，输出地址：", rtsp_output_url)
print("按 Ctrl + C 停止")

# 4. 主循环：读取 → YOLO检测 → 灰度 + 画框 → 推流
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ 读取失败，退出")
            break

        # ===================== YOLO 目标检测 =====================
        results = model(frame, conf=0.25)  # conf=置信度阈值

        # 在帧上画检测框
        annotated_frame = results[0].plot()

        # 转灰度图（保留检测框）
        gray_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2GRAY)
        # ========================================================

        # 写入FFmpeg推流
        try:
            process.stdin.write(gray_frame.tobytes())
        except BrokenPipeError:
            print("❌ FFmpeg 异常关闭")
            break

except KeyboardInterrupt:
    print("\n🛑 手动停止")

finally:
    # 释放所有资源
    cap.release()
    try:
        process.stdin.close()
    except:
        pass
    process.wait()
    cv2.destroyAllWindows()
    print("✅ 全部资源已释放")