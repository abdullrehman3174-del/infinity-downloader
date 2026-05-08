from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)

# 1. Folder Setup
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def home():
    return "Infinity Downloader API is Running Live! 🚀"

@app.route('/download', methods=['GET'])
def infinity_engine():
    video_url = request.args.get('url')
    quality_choice = request.args.get('quality', '720p (MP4)') # Default quality
    
    if not video_url:
        return jsonify({"error": "Link missing!"}), 400

    # 2. Dynamic Filename Setup
    # Audio ke liye .mp3 aur video ke liye .mp4
    is_audio = "Audio" in quality_choice
    ext = "mp3" if is_audio else "mp4"
    output_filename = os.path.join(DOWNLOAD_FOLDER, f"infinity_download.{ext}")

    # 3. Enhanced yt-dlp Options for HD & Stability
    ydl_opts = {
        # HD Quality Logic: Best video + Best audio merge
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best' if not is_audio else 'bestaudio/best',
        'outtmpl': output_filename,
        'merge_output_format': 'mp4' if not is_audio else None,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }] if is_audio else [],
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
        # TikTok/YouTube block se bachne ke liye Headers
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    }

    try:
        # Purani file saaf karna
        if os.path.exists(output_filename):
            os.remove(output_filename)

        # 4. Core Download Process
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url])
        
        return send_file(output_filename, as_attachment=True)

    except Exception as e:
        error_msg = str(e)
        print(f"Error: {error_msg}")
        # IP Block ya connectivity issue handle karna
        if "blocked" in error_msg.lower():
            return jsonify({"error": "IP Blocked by Provider. Try using a VPN or deploy to Render."}), 403
        return jsonify({"error": error_msg}), 500

if __name__== '__main__':
    # Render/Local dono ke liye port setup
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)