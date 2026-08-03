from flask import Flask, request, render_template, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/extract', methods=['POST'])
def extract():
    data = request.json
    url = data.get('url')
    
    if not url or 'spotify.com' not in url:
        return jsonify({'error': 'Please provide a valid Spotify link.'}), 400
        
    try:
        # User-Agent to mimic a browser, Spotify might block requests without it
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # In Spotify, the album art is usually in the og:image meta tag
        meta_tag = soup.find('meta', property='og:image')
        
        if meta_tag and meta_tag.get('content'):
            return jsonify({'cover_art_url': meta_tag['content']})
        else:
            return jsonify({'error': 'Could not find album art in the page DOM.'}), 404
            
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Failed to fetch the URL: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5555)
