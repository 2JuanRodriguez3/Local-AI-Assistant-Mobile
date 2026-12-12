import argparse
import secrets
import threading
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string # type: ignore

PERSONALITIES = {
    'Atlas': 'You are Atlas, a friendly, professional assistant. Explain clearly and patiently.',
    'Jester': 'You are Jester, a playful comedian. Use witty jokes, puns and light sarcasm while answering accurately.',
    'Reaper': 'You are Reaper, a hardened post-apocalyptic survivor. Speak in a serious, terse, strategic and dramatic style. Give practical, accurate advice.'
}
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32768
lock = threading.Lock()
model = None
access_code = secrets.token_hex(4)

@app.get('/')
def home():
    return render_template_string(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))

@app.post('/chat')
def chat():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or data.get('code') != access_code:
        return jsonify(error='Incorrect access code.'), 403
    persona = data.get('persona')
    history = data.get('history', [])
    if not isinstance(persona, str) or persona not in PERSONALITIES or not isinstance(history, list) or not history:
        return jsonify(error='Invalid conversation.'), 400
    messages = [{'role':'system','content':PERSONALITIES[persona]}]
    for item in history[-7:]:
        if not isinstance(item, dict) or item.get('role') not in ('user','assistant') or not isinstance(item.get('content'), str):
            return jsonify(error='Invalid message.'), 400
        messages.append({'role':item['role'],'content':item['content'][:1500]})
    if messages[-1]['role'] != 'user':
        return jsonify(error='Enter a message.'), 400
    try:
        with lock:
            result = model.create_chat_completion(messages=messages, max_tokens=256, temperature=0.3)
        reply = result['choices'][0]['message']['content']
        if not reply:
            return jsonify(error='No response generated.'), 502
        return jsonify(reply=reply)
    except Exception as exc:
        print(exc)
        return jsonify(error='Model generation failed. Check the desktop terminal.'), 500

if __name__ == '__main__':
    from llama_cpp import Llama # type: ignore
    parser = argparse.ArgumentParser()
    parser.add_argument('model', help='Path to a text GGUF model')
    parser.add_argument('--gpu-layers', type=int, default=0)
    args = parser.parse_args()
    model = Llama(model_path=args.model, n_ctx=2048, n_threads=4, n_gpu_layers=args.gpu_layers, verbose=False)
    print('Phone access code:', access_code, flush=True)
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
