import subprocess
import os

def compress_video(input_path, output_path, target_size_mb):
    # Get video duration
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", input_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    duration = float(probe.stdout.strip())

    # Target size in bits
    target_size_bits = target_size_mb * 8 * 1024 * 1024

    # Reserve audio bitrate (128 kbps)
    audio_bitrate = 128 * 1024
    video_bitrate = int((target_size_bits / duration) - audio_bitrate)

    # Ensure sane bitrate (min 300 kbps)
    video_bitrate_kbps = max(300, video_bitrate // 1024)

    # --- First pass ---
    subprocess.run([
        "ffmpeg", "-y", "-i", input_path,
        "-c:v", "libx264", "-b:v", f"{video_bitrate_kbps}k",
        "-preset", "slow", "-pass", "1", "-an",
        "-f", "mp4", os.devnull
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # --- Second pass ---
    subprocess.run([
        "ffmpeg", "-y", "-i", input_path,
        "-c:v", "libx264", "-b:v", f"{video_bitrate_kbps}k",
        "-preset", "slow", "-pass", "2",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",  # web-friendly
        output_path
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    print(f"✅ Compressed video saved to {output_path} with target ~{target_size_mb} MB")
