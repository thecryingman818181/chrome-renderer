from flask import Flask, request, jsonify
from playwright.sync_api import sync_playwright
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.route('/')
def home():
    return jsonify({
        "status": "running",
        "service": "Chrome Renderer",
        "endpoints": {
            "/health": "Check service health",
            "/render": "POST with {url, wait, timeout}"
        }
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "message": "Service is running"})

@app.route('/render', methods=['POST'])
def render():
    try:
        data = request.get_json()
        url = data.get('url')
        wait = data.get('wait', 3)
        timeout = data.get('timeout', 20)
        
        if not url:
            return jsonify({"error": "URL required"}), 400
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=timeout * 1000)
            page.wait_for_timeout(wait * 1000)
            
            html = page.content()
            title = page.title()
            
            browser.close()
            
            return jsonify({
                "status": "success",
                "html": html,
                "title": title,
                "url": url
            })
            
    except Exception as e:
        logging.error(f"Error rendering {url}: {str(e)}")
        return jsonify({
            "status": "error",
            "error": str(e),
            "url": url
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
