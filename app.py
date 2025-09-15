from flask import Flask, request, send_file, render_template
from flask_cors import CORS

import os
import uuid
import threading
from video_compressor import compress_video
from compressor import compress_image

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
UPLOAD_FOLDER = 'temp'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/compress', methods=['POST'])
def compress():
    try:
        file = request.files['file']
        target_size_kb = int(request.form['target_size_kb'])

        ext = file.filename.lower().split('.')[-1]
        file_id = uuid.uuid4().hex
        input_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_input.{ext}")
        output_path = os.path.join(UPLOAD_FOLDER, f"{file_id}_compressed.{ext}")

        file.save(input_path)

        # --- 🔹 Enforce same logic as frontend ---
        if ext in ['jpg', 'jpeg', 'png']:
            if target_size_kb > 3:  # > 3KB not allowed
                return "❌ Images must not exceed 3 KB target size.", 400
            compress_image(input_path, output_path, target_size_kb * 1024)
        
        elif ext in ['mp4', 'mov', 'avi']:
            if target_size_kb < 10 * 1024:  # < 10MB not allowed
                return "❌ Videos must be at least 10 MB target size.", 400
            compress_video(input_path, output_path, target_size_kb // 1024)  # pass MB to compressor


        else:
            return "❌ Unsupported file format.", 400

        return send_file(output_path, as_attachment=True)

    except Exception as e:
        return str(e), 500

    finally:
        # Clean up input/output files after response
        def safe_remove(path):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass

        # Delay cleanup so send_file finishes
        threading.Timer(5.0, safe_remove, args=(input_path,)).start()
        threading.Timer(5.0, safe_remove, args=(output_path,)).start()


if __name__ == '__main__':
    app.run(debug=True)
