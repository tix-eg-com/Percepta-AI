from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime
import random
import re

app = Flask(__name__)

# Data storage
DATA_FILE = 'learning_data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'vocabulary': [],
        'user_level': 'beginner',
        'practice_history': []
    }

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Sentence templates by level
SENTENCE_TEMPLATES = {
    'beginner': [
        {'ar': 'أنا أحب {word}', 'en': 'I love {word}', 'structure': 'I + verb + noun'},
        {'ar': 'هذا {word} جميل', 'en': 'This {word} is beautiful', 'structure': 'This + noun + is + adjective'},
        {'ar': 'أنا أريد {word}', 'en': 'I want {word}', 'structure': 'I + want + noun'},
        {'ar': 'أين {word}؟', 'en': 'Where is the {word}?', 'structure': 'Where + is + the + noun'},
        {'ar': 'أنا {word} كل يوم', 'en': 'I {word} every day', 'structure': 'I + verb + every day'},
    ],
    'intermediate': [
        {'ar': 'أنا كنت {word} عندما اتصلت بي', 'en': 'I was {word} when you called me', 'structure': 'Past continuous + when + past simple'},
        {'ar': 'إذا كان لديك {word}، يمكنك أن تفعل ذلك', 'en': 'If you have {word}, you can do it', 'structure': 'If + present + can + verb'},
        {'ar': 'أنا أحب {word} لأنه مفيد', 'en': 'I like {word} because it is useful', 'structure': 'I like + noun + because + reason'},
        {'ar': 'هل يمكنك أن {word} معي؟', 'en': 'Can you {word} with me?', 'structure': 'Can you + verb + with me'},
        {'ar': 'أنا أفضل {word} على الآخر', 'en': 'I prefer {word} to the other', 'structure': 'I prefer + noun + to + noun'},
    ],
    'advanced': [
        {'ar': 'لو كنت قد {word}، لكان الوضع مختلفاً', 'en': 'If I had {word}, the situation would have been different', 'structure': 'Third conditional'},
        {'ar': 'على الرغم من {word}، نجحت في تحقيق هدفي', 'en': 'Despite {word}, I managed to achieve my goal', 'structure': 'Despite + noun + main clause'},
        {'ar': 'ليس فقط {word}، بل أيضاً...', 'en': 'Not only {word}, but also...', 'structure': 'Not only...but also'},
        {'ar': 'كلما {word} أكثر، كلما تحسنت', 'en': 'The more I {word}, the better I get', 'structure': 'The more...the more'},
        {'ar': 'أتمنى لو كنت {word}', 'en': 'I wish I had {word}', 'structure': 'I wish + past perfect'},
    ]
}

def check_grammar(user_sentence, correct_sentence):
    """Check grammar and provide feedback"""
    user_words = user_sentence.lower().strip().split()
    correct_words = correct_sentence.lower().strip().split()
    
    # Calculate similarity
    common_words = set(user_words) & set(correct_words)
    accuracy = len(common_words) / max(len(correct_words), 1) * 100
    
    feedback = []
    
    # Check word order
    if user_words != correct_words:
        feedback.append({
            'type': 'word_order',
            'message': 'تحقق من ترتيب الكلمات (Check word order)'
        })
    
    # Check missing words
    missing = set(correct_words) - set(user_words)
    if missing:
        feedback.append({
            'type': 'missing_words',
            'message': f'كلمات ناقصة (Missing words): {", ".join(missing)}'
        })
    
    # Check extra words
    extra = set(user_words) - set(correct_words)
    if extra:
        feedback.append({
            'type': 'extra_words',
            'message': f'كلمات زائدة (Extra words): {", ".join(extra)}'
        })
    
    # Check capitalization
    if user_sentence[0].islower() and correct_sentence[0].isupper():
        feedback.append({
            'type': 'capitalization',
            'message': 'ابدأ الجملة بحرف كبير (Start with capital letter)'
        })
    
    # Check punctuation
    if not user_sentence.endswith(('.', '!', '?')) and correct_sentence.endswith(('.', '!', '?')):
        feedback.append({
            'type': 'punctuation',
            'message': 'لا تنسى علامة الترقيم (Don\'t forget punctuation)'
        })
    
    return {
        'accuracy': round(accuracy, 2),
        'is_correct': accuracy >= 95,
        'feedback': feedback,
        'correct_sentence': correct_sentence
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/add_word', methods=['POST'])
def add_word():
    data = load_data()
    word_data = request.json
    
    word_entry = {
        'word': word_data['word'],
        'translation': word_data.get('translation', ''),
        'type': word_data.get('type', 'noun'),
        'added_date': datetime.now().isoformat()
    }
    
    data['vocabulary'].append(word_entry)
    save_data(data)
    
    return jsonify({'success': True, 'word': word_entry})

@app.route('/api/get_vocabulary', methods=['GET'])
def get_vocabulary():
    data = load_data()
    return jsonify(data['vocabulary'])

@app.route('/api/generate_sentence', methods=['POST'])
def generate_sentence():
    data = load_data()
    request_data = request.json
    
    level = data.get('user_level', 'beginner')
    vocabulary = data['vocabulary']
    
    if not vocabulary:
        return jsonify({'error': 'أضف كلمات أولاً (Add words first)'}), 400
    
    # Select random word
    word = random.choice(vocabulary)
    
    # Select random template
    templates = SENTENCE_TEMPLATES[level]
    template = random.choice(templates)
    
    # Generate sentence
    arabic_sentence = template['ar'].replace('{word}', word['translation'] or word['word'])
    english_sentence = template['en'].replace('{word}', word['word'])
    
    return jsonify({
        'arabic_sentence': arabic_sentence,
        'english_sentence': english_sentence,
        'structure': template['structure'],
        'word_used': word['word'],
        'level': level
    })

@app.route('/api/check_answer', methods=['POST'])
def check_answer():
    request_data = request.json
    user_answer = request_data['user_answer']
    correct_answer = request_data['correct_answer']
    
    result = check_grammar(user_answer, correct_answer)
    
    # Save to history
    data = load_data()
    data['practice_history'].append({
        'date': datetime.now().isoformat(),
        'user_answer': user_answer,
        'correct_answer': correct_answer,
        'accuracy': result['accuracy'],
        'is_correct': result['is_correct']
    })
    save_data(data)
    
    return jsonify(result)

@app.route('/api/set_level', methods=['POST'])
def set_level():
    data = load_data()
    level = request.json['level']
    
    if level in ['beginner', 'intermediate', 'advanced']:
        data['user_level'] = level
        save_data(data)
        return jsonify({'success': True, 'level': level})
    
    return jsonify({'error': 'Invalid level'}), 400

@app.route('/api/get_stats', methods=['GET'])
def get_stats():
    data = load_data()
    history = data['practice_history']
    
    if not history:
        return jsonify({
            'total_practices': 0,
            'average_accuracy': 0,
            'correct_count': 0,
            'vocabulary_count': len(data['vocabulary'])
        })
    
    total = len(history)
    correct = sum(1 for h in history if h['is_correct'])
    avg_accuracy = sum(h['accuracy'] for h in history) / total
    
    return jsonify({
        'total_practices': total,
        'average_accuracy': round(avg_accuracy, 2),
        'correct_count': correct,
        'vocabulary_count': len(data['vocabulary']),
        'current_level': data['user_level']
    })

@app.route('/api/delete_word/<int:index>', methods=['DELETE'])
def delete_word(index):
    data = load_data()
    if 0 <= index < len(data['vocabulary']):
        deleted = data['vocabulary'].pop(index)
        save_data(data)
        return jsonify({'success': True, 'deleted': deleted})
    return jsonify({'error': 'Invalid index'}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
