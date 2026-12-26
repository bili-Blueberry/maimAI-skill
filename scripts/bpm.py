import librosa
import numpy as np
import os
import sys


def detect_bpm(file_path):
    """自动检测 MP3 文件 BPM"""

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"找不到文件：{file_path}")

    print(f"正在分析：{os.path.basename(file_path)}")

    # 加载音频
    y, sr = librosa.load(file_path, sr=22050, mono=True)

    # 检测节拍
    tempo, beat_frames = librosa.beat.beat_track(
        y=y,
        sr=sr,
        units="frames",
        trim=False
    )

    # 获取 BPM 数值
    bpm = float(np.asarray(tempo).reshape(-1)[0])

    # 使用 onset strength 辅助分析
    onset_env = librosa.onset.onset_strength(
        y=y,
        sr=sr
    )

    # 计算更细致的节奏估计
    tempogram = librosa.feature.tempogram(
        onset_envelope=onset_env,
        sr=sr
    )

    tempo_candidates = librosa.feature.tempo(
        onset_envelope=onset_env,
        sr=sr,
        aggregate=np.median
    )

    estimated_bpm = float(
        np.asarray(tempo_candidates).reshape(-1)[0]
    )

    duration = librosa.get_duration(y=y, sr=sr)

    return {
        "bpm": bpm,
        "estimated_bpm": estimated_bpm,
        "duration": duration,
        "sample_rate": sr,
        "beat_count": len(beat_frames)
    }


if __name__ == "__main__":

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("请输入 MP3 文件路径：").strip('"')

    try:
        result = detect_bpm(file_path)

        print("\n========== BPM 分析结果 ==========")
        print(f"节拍 BPM：{result['bpm']:.2f}")
        print(f"辅助估算：{result['estimated_bpm']:.2f}")
        print(f"音频时长：{result['duration']:.2f} 秒")
        print(f"采样率：{result['sample_rate']} Hz")
        print(f"检测到的节拍数：{result['beat_count']}")
        print("==================================")

    except Exception as e:
        print(f"分析失败：{e}")
