from flask import Flask, request, jsonify
from flask_cors import CORS
from agents import app as agent_app

flask_app = Flask(__name__)
CORS(flask_app)

# Store state in memory (simple for workshop)
current_state = {
    "action": "",
    "steps": [],
    "topic": "",
    "days": 0,
    "current_step": 0,
    "test": None,
    "user_answers": None,
    "score": None,
    "pass_score": None,
    "passed": False
}

@flask_app.route('/api/generate-roadmap', methods=['POST'])
def generate_roadmap():
    """Generate learning roadmap for a topic"""
    data = request.json
    topic = data.get('topic')
    days = data.get('days', 14)
    
    # Update state
    current_state['action'] = 'generate_roadmap'
    current_state['topic'] = topic
    current_state['days'] = days
    current_state['current_step'] = 0
    
    # Invoke agent
    result = agent_app.invoke(current_state)
    current_state.update(result)
    
    return jsonify({
        'success': True,
        'roadmap': current_state['steps'],
        'current_step': current_state['current_step']
    })

@flask_app.route('/api/generate-test', methods=['POST'])
def generate_test():
    """Generate test for current step"""
    data = request.json
    step_index = data.get('step_index')
    
    # Update state
    current_state['action'] = 'generate_test'
    current_state['current_step'] = step_index
    
    # Invoke agent
    result = agent_app.invoke(current_state)
    current_state.update(result)
    
    # Format test questions for frontend
    questions = []
    for q in current_state['test']:
        questions.append({
            'question': q.question,
            'options': q.options,
            'score': q.score
        })
    
    return jsonify({
        'success': True,
        'questions': questions,
        'pass_score': current_state['pass_score']
    })

@flask_app.route('/api/submit-test', methods=['POST'])
def submit_test():
    """Submit test answers and get results"""
    data = request.json
    answers = data.get('answers')

    print(answers)
    
    # Update state
    current_state['action'] = 'submit_test'
    current_state['user_answers'] = answers
    
    # Invoke agent
    result = agent_app.invoke(current_state)
    current_state.update(result)
    
    # Calculate score
    score = 0
    for i, question in enumerate(current_state['test']):
        if question.correct_option == answers[i]:
            score += question.score
    
    return jsonify({
        'success': True,
        'passed': current_state['passed'],
        'score': score,
        'pass_score': current_state['pass_score'],
        'current_step': current_state['current_step']
    })



if __name__ == '__main__':
    flask_app.run(debug=True, port=5000)