from flask import Flask, request, jsonify
from graphs import app as graph_app, llm, Lesson, Quiz, Explanation

app = Flask(__name__)



@app.route('/api/generate-roadmap', methods=['POST'])
def generate_roadmap():
    try:
        data = request.get_json()
        subject = data.get('subject')
        weak_topic = data.get('weak_topic')
        days = data.get('days')
        
        if not all([subject, weak_topic, days]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Create state matching your original format
        state = {
            'subject': subject,
            'weak_topic': weak_topic,
            'days': int(days),
            'current_topic': '',
            'action': 'roadmap',
            'steps': [],
            'important_topics': []
        }
        
        # Invoke the graph
        result = graph_app.invoke(state)
        print(result)
        
        return jsonify({
            'steps': result['steps'],
            'important_topics': result['important_topics']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/teach', methods=['POST'])
def teach():
    try:
        data = request.get_json()
        current_topic = data.get('current_topic')
        
        if not current_topic:
            return jsonify({'error': 'Missing current_topic'}), 400
        
        # Use the Lesson model directly since teach() prints and doesn't return lesson data
        structured_llm = llm.with_structured_output(Lesson)
        prompt = f"you are a friendly ai teacher, explain this topic {current_topic} in simple terms for a beggineer, the content should be simple and efficeint for exams. also return some sample questions"
        output = structured_llm.invoke(prompt)
        
        return jsonify({
            'lesson_text': output.lesson_text,
            'sample_questions': [
                {'question': q.question, 'answer': q.answer} 
                for q in output.sample_questions
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/quiz', methods=['POST'])
def create_quiz():
    try:
        data = request.get_json()
        current_topic = data.get('current_topic')
        
        if not current_topic:
            return jsonify({'error': 'Missing current_topic'}), 400
        
        # Use the Quiz model directly since quiz() does interactive input/output
        structured_llm = llm.with_structured_output(Quiz)
        prompt = f"create 3 sample practice questions on the topic {current_topic}"
        output = structured_llm.invoke(prompt)
        
        return jsonify({
            'questions': [
                {'question': q.question, 'answer': q.answer} 
                for q in output.questions
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/evaluate', methods=['POST'])
def evaluate_answer():
    try:
        data = request.get_json()
        question = data.get('question')
        answer = data.get('answer')
        
        if not all([question, answer]):
            return jsonify({'error': 'Missing question or answer'}), 400
        
        # Use the Explanation model directly
        structured_llm = llm.with_structured_output(Explanation)
        prompt = f'evaluate {answer} for question {question} and give a feedback or explanation'
        result = structured_llm.invoke(prompt)
        
        return jsonify({
            'correct': result.correct,
            'explanation': result.explanation
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)