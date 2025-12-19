from flask import Flask, render_template, request, jsonify, send_file, url_for
import yt_dlp
import os
import re
import json

app = Flask(__name__)

# Function to validate YouTube URL
def is_valid_youtube_url(url):
    pattern = r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
    return re.match(pattern, url) is not None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/results', methods=['POST'])
def results():
    url = request.form.get('url')
    if not url or not is_valid_youtube_url(url):
        return jsonify({'error': 'Invalid YouTube URL. Please provide a valid link.'}), 400
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            streams = []
            for fmt in info['formats']:
                if fmt.get('ext') in ['mp4', 'm4a'] and fmt.get('filesize'):
                    streams.append({
                        'format_id': fmt['format_id'],
                        'quality': fmt.get('resolution', 'Audio') or 'Audio',
                        'format': fmt['ext'].upper(),
                        'filesize': f"{fmt['filesize'] / (1024*1024):.2f} MB",
                        'type': 'video' if fmt.get('vcodec') != 'none' else 'audio'
                    })
            video_data = {
                'title': info['title'],
                'thumbnail': info['thumbnail'],
                'duration': info['duration'],
                'channel': info['uploader'],
                'streams': streams[:10],  # Limit to top 10 for UI
                'url': url  # Pass URL for download
            }
        return render_template('results.html', video=video_data)
    except Exception as e:
        return jsonify({'error': f'Error fetching video: {str(e)}'}), 500

@app.route('/download/<format_id>')
def download(format_id):
    url = request.args.get('url')
    if not url or not is_valid_youtube_url(url):
        return jsonify({'error': 'Invalid URL'}), 400
    
    try:
        ydl_opts = {
            'outtmpl': 'downloads/%(title)s.%(ext)s',
            'format': format_id,
            'quiet': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            return send_file(filename, as_attachment=True, download_name=os.path.basename(filename))
    except Exception as e:
        return jsonify({'error': f'Download failed: {str(e)}'}), 500

if __name__ == '__main__':
    if not os.path.exists('downloads'):
        os.makedirs('downloads')
    app.run(debug=True)