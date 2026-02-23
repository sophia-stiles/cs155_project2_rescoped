# html_generator.py

import json
from typing import Any


def generate_video_options(videos: list[str], annotations_data: dict[str, Any]) -> str:
    """Generate HTML options for video selection."""
    options = []
    for i, video_file in enumerate(videos):
        selected = "selected" if i == 0 else ""
        data = annotations_data.get(video_file, {})
        ann_count = len(data.get("annotations", []))
        options.append(f'<option value="{video_file}" {selected}>{video_file} ({ann_count} annotations)</option>')
    return "\n".join(options)


def generate_html_content(
    videos: list[str],
    annotations_data: dict[str, Any],
    video_paths: dict[str, str],
    durations_data: dict[str, Any],
) -> str:
    """Generates the complete HTML content for the video annotation visualizer.

    Args:
        videos: A list of video filenames.
        annotations_data: A dictionary containing the annotation data for all videos.
        video_paths: A dictionary mapping video filenames to their server paths.
        durations_data: A dictionary mapping video ids to duration metadata.

    Returns:
        The complete HTML content as a string.
    """
    video_options_html = generate_video_options(videos, annotations_data)
    annotations_data_json = json.dumps(annotations_data, indent=2)
    video_paths_json = json.dumps(video_paths, indent=2)

    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Video Annotation Visualizer</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen,
                         Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f0f2f5;
            color: #333;
            overflow: hidden;
        }}
        .container {{
            max-width: 100%;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .header h1 {{
            font-size: 2em;
            color: #1a237e;
        }}
        .main-content {{
            display: flex;
            height: calc(100vh - 100px);
        }}
        .panel {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            padding: 20px;
            overflow: auto;
        }}
        .video-panel {{
            flex: 0 0 50%;
            min-width: 300px;
            display: flex;
            flex-direction: column;
        }}
        .annotations-panel {{
            flex: 1 1 auto;
            min-width: 300px;
            display: flex;
            flex-direction: column;
        }}
        .annotations-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #e8eaf6;
            padding-bottom: 8px;
            margin-bottom: 15px;
        }}
        .annotations-header h3 {{
            border-bottom: none;
            padding-bottom: 0;
            margin-bottom: 0;
        }}
        .resizer {{
            flex: 0 0 10px;
            background: #e0e0e0;
            cursor: col-resize;
            border-left: 1px solid #ccc;
            border-right: 1px solid #ccc;
        }}
        .resizer:hover {{
            background: #bdbdbd;
        }}
        h3 {{
            color: #3f51b5;
            border-bottom: 2px solid #e8eaf6;
            padding-bottom: 8px;
            margin-top: 0;
            margin-bottom: 15px;
        }}
        .video-selector select {{
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            margin-bottom: 20px;
        }}
        .video-container {{
            background: #000;
            border-radius: 8px;
            overflow: hidden;
        }}
        .video-player {{
            width: 100%;
            height: auto;
            background: #000;
        }}
        .save-btn {{
            padding: 8px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            font-weight: bold;
            color: white;
            background-color: #4CAF50;
        }}
        .save-btn:hover {{
            background-color: #388E3C;
        }}
        .save-btn:active {{
            background-color: #2E7D32;
        }}
        #saveStatus {{
            font-size: 13px;
            margin-right: 10px;
            font-weight: bold;
        }}
        .annotation-item {{
            background: #f8f9fa;
            padding: 12px;
            margin: 8px 0;
            border-radius: 5px;
            border-left: 4px solid #FF5722;
        }}
        .annotation-item.active {{
            background: #fff3e0;
            border-left: 4px solid #ff9800;
            box-shadow: 0 1px 4px rgba(255, 152, 0, 0.2);
        }}
        .annotation-time {{
            font-weight: bold;
            color: #FF5722;
            font-size: 14px;
            margin-bottom: 6px;
        }}
        .annotation-text-field {{
            width: 100%;
            min-height: 40px;
            padding: 6px 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-family: inherit;
            font-size: 14px;
            line-height: 1.4;
            box-sizing: border-box;
            resize: vertical;
            background: #fffde7;
        }}
        .annotation-text-field:focus {{
            outline: 2px solid #ff9800;
            border-color: #ff9800;
        }}
        .annotation-audio-text {{
            color: #555;
            font-size: 0.9em;
            line-height: 1.35;
            background: #e3f2fd;
            border-radius: 4px;
            padding: 6px 8px;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }}
        .annotation-list {{
            flex: 1;
            overflow-y: auto;
        }}
        .no-annotations {{
            color: #777;
            font-style: italic;
            text-align: center;
            padding: 20px;
        }}
        .save-toast {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(0, 0, 0, 0.5);
            z-index: 9999;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.3s ease;
        }}
        .save-toast.visible {{
            opacity: 1;
            pointer-events: auto;
        }}
        .save-toast-box {{
            background: #fff;
            border-radius: 16px;
            padding: 40px 60px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            transform: scale(0.8);
            transition: transform 0.3s ease;
        }}
        .save-toast.visible .save-toast-box {{
            transform: scale(1);
        }}
        .save-toast-icon {{
            font-size: 64px;
            line-height: 1;
            margin-bottom: 12px;
        }}
        .save-toast-icon.success {{
            color: #4CAF50;
        }}
        .save-toast-icon.error {{
            color: #f44336;
        }}
        .save-toast-msg {{
            font-size: 28px;
            font-weight: 700;
            color: #333;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Video Annotation Visualizer</h1>
        </div>

        <div class="main-content">
            <div class="panel video-panel" id="leftPanel">
                <h3>Video</h3>
                <div class="video-selector">
                    <select id="videoSelect" onchange="changeVideo()">
                        {video_options_html}
                    </select>
                </div>

                <div class="video-container">
                    <video id="videoPlayer" class="video-player" controls>
                        <source id="videoSource" src="" type="video/mp4">
                        Your browser does not support the video tag.
                    </video>
                </div>
            </div>

            <div class="resizer" id="resizer"></div>

            <div class="panel annotations-panel" id="rightPanel">
                <div class="annotations-header">
                    <h3>Annotations</h3>
                    <div style="display: flex; align-items: center;">
                        <span id="saveStatus"></span>
                        <button class="save-btn" onclick="saveAnnotations()">Save</button>
                    </div>
                </div>
                <div class="annotation-list" id="annotationList">
                    <div class="no-annotations">Select a video to see annotations.</div>
                </div>
            </div>
        </div>
    </div>

    <div class="save-toast" id="saveToast">
        <div class="save-toast-box">
            <div class="save-toast-icon" id="saveToastIcon"></div>
            <div class="save-toast-msg" id="saveToastMsg"></div>
        </div>
    </div>

    <script>
        function showSaveToast(success, message) {{
            const toast = document.getElementById('saveToast');
            const icon = document.getElementById('saveToastIcon');
            const msg = document.getElementById('saveToastMsg');
            icon.textContent = success ? '\u2713' : '\u2717';
            icon.className = 'save-toast-icon ' + (success ? 'success' : 'error');
            msg.textContent = message;
            toast.classList.add('visible');
            setTimeout(() => {{ toast.classList.remove('visible'); }}, 900);
        }}

        const annotationsData = {annotations_data_json};
        const videoPaths = {video_paths_json};
        let currentVideo = Object.keys(annotationsData)[0];
        let videoPlayer = null;
        function escapeHtml(s) {{
            if (s == null || s === undefined) return '';
            return String(s)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#39;');
        }}

        document.addEventListener('DOMContentLoaded', function() {{
            videoPlayer = document.getElementById('videoPlayer');
            if (videoPlayer) {{
                videoPlayer.addEventListener('timeupdate', function() {{
                    highlightActiveAnnotations();
                }});
            }}

            const resizer = document.getElementById('resizer');
            const leftPanel = document.getElementById('leftPanel');
            let isResizing = false;

            resizer.addEventListener('mousedown', function(e) {{
                e.preventDefault();
                isResizing = true;
                document.addEventListener('mousemove', handleMouseMove);
                document.addEventListener('mouseup', stopResize);
            }});

            function handleMouseMove(e) {{
                if (!isResizing) return;
                const container = resizer.parentElement;
                const containerRect = container.getBoundingClientRect();
                let newLeftWidth = e.clientX - containerRect.left;
                const minWidth = 250;
                if (newLeftWidth < minWidth) newLeftWidth = minWidth;
                if (newLeftWidth > container.clientWidth - minWidth) {{
                    newLeftWidth = container.clientWidth - minWidth;
                }}
                leftPanel.style.flexBasis = newLeftWidth + 'px';
            }}

            function stopResize() {{
                isResizing = false;
                document.removeEventListener('mousemove', handleMouseMove);
                document.removeEventListener('mouseup', stopResize);
            }}

            if (Object.keys(annotationsData).length > 0) {{
                changeVideo();
            }}
        }});

        function changeVideo() {{
            currentVideo = document.getElementById('videoSelect').value;
            const videoPath = videoPaths[currentVideo];

            const videoContainer = document.querySelector('.video-container');
            videoContainer.innerHTML = `
                <video id="videoPlayer" class="video-player" controls>
                    <source id="videoSource" src="${{videoPath}}" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
            `;
            videoPlayer = document.getElementById('videoPlayer');
            videoPlayer.addEventListener('timeupdate', function() {{
                highlightActiveAnnotations();
            }});
            videoPlayer.load();

            document.getElementById('saveStatus').textContent = '';
            renderAnnotations();
        }}

        function renderAnnotations() {{
            const data = annotationsData[currentVideo];
            const listEl = document.getElementById('annotationList');
            if (!data || !data.annotations || data.annotations.length === 0) {{
                listEl.innerHTML = '<div class="no-annotations">No annotations for this video.</div>';
                return;
            }}

            listEl.innerHTML = data.annotations.map((ann, idx) => {{
                let html = `<div class="annotation-item" data-start="${{ann.start}}" data-end="${{ann.end}}">`;
                html += `<div class="annotation-time">[${{escapeHtml(ann.start_str)}} - ${{escapeHtml(ann.end_str)}}]</div>`;
                html += `<div><b>Text:</b></div>`;
                html += `<textarea class="annotation-text-field" data-ann-idx="${{idx}}"` +
                        ` oninput="onTextEdit(this, ${{idx}})">${{escapeHtml(ann.text)}}</textarea>`;
                if (ann.audio) {{
                    html += `<div style="margin-top:6px"><b>Audio:</b></div>`;
                    html += `<div class="annotation-audio-text">${{escapeHtml(ann.audio)}}</div>`;
                }}
                html += `</div>`;
                return html;
            }}).join('');
        }}

        function onTextEdit(el, idx) {{
            const data = annotationsData[currentVideo];
            if (data && data.annotations[idx]) {{
                data.annotations[idx].text = el.value;
            }}
        }}

        function highlightActiveAnnotations() {{
            if (!videoPlayer) return;
            const currentTime = videoPlayer.currentTime;
            const items = document.querySelectorAll('.annotation-item');
            items.forEach(item => {{
                const start = parseFloat(item.dataset.start);
                const end = parseFloat(item.dataset.end);
                if (currentTime >= start && currentTime <= end) {{
                    item.classList.add('active');
                }} else {{
                    item.classList.remove('active');
                }}
            }});
        }}

        async function saveAnnotations() {{
            const data = annotationsData[currentVideo];
            if (!data || !data.annotations) return;

            const statusEl = document.getElementById('saveStatus');
            statusEl.textContent = 'Saving...';
            statusEl.style.color = '#ff9800';

            const payload = {{
                youtube_id: data.youtube_id,
                annotations: data.annotations.map(ann => ({{
                    text: ann.text,
                    t0: ann.start_str,
                    t1: ann.end_str
                }}))
            }};

            try {{
                const response = await fetch('/save-annotations', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify(payload)
                }});

                if (response.ok) {{
                    statusEl.textContent = 'Saved!';
                    statusEl.style.color = '#4CAF50';
                    showSaveToast(true, 'Annotations Saved!');
                }} else {{
                    const error = await response.text();
                    statusEl.textContent = 'Error: ' + error;
                    statusEl.style.color = '#f44336';
                    showSaveToast(false, 'Save Failed');
                }}
            }} catch (e) {{
                statusEl.textContent = 'Network Error: ' + e.message;
                statusEl.style.color = '#f44336';
                showSaveToast(false, 'Network Error');
            }}

            setTimeout(() => {{ statusEl.textContent = ''; }}, 4000);
        }}
    </script>
</body>
</html>"""
    return html_content
