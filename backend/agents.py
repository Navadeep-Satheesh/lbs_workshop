from typing import TypedDict , List, Optional
from langgraph.graph import StateGraph , END 
from langchain_google_genai import ChatGoogleGenerativeAI
import json 
import os
import time
from pydantic import BaseModel , Field 

import dotenv

dotenv.load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash",
    temperature=0, 
    api_key = api_key 
)

class State(TypedDict):
    action : str 
    steps : List[str]
    topic : str
    days : int 
    current_step : int 

    test : Optional[List[str]]
    user_answers : Optional[List[int]]
    score : Optional[int]
    pass_score : Optional[int]
    passed : bool

class RoadmapSchema(BaseModel):
    steps : List[str] = Field(description="A list of topics to learn")

class QuestionSchema(BaseModel):
    question : str = Field("question")
    options : List[str] = Field("list of option of the questions")
    correct_option : int = Field("index of correct option eg :0,1,2,3")
    score:int = Field("score of the question")

class TestSchema(BaseModel):
    questions : List[QuestionSchema]
    pass_score :int = Field("min pass score of the test")


def entry_node(state: State):
    return state
    


def router(state : State):
    if state['action'] == 'generate_roadmap':
        return 'generate_roadmap'
    elif state['action'] == 'generate_test':
        return 'generate_test'
    elif state['action'] == 'submit_test':
        return 'submit_test'


def generate_roadmap(state : State):

    structured_llm = llm.with_structured_output(RoadmapSchema)
    roadmap = structured_llm.invoke(
        f'''
        Create roadmap to learn topic:{state['topic']} in {state['days']} days
        '''
    )
    steps = roadmap.steps
    state['steps'] =  steps
    state['current_step'] = 0
    return state 

def generate_test(state : State):
    
    current_topic = state['steps'][state['current_step']]
    structred_llm = llm.with_structured_output(TestSchema)
    prompt =  f'''
    you are a learning assistant currently teaching  {state['topic']} 
    with the roadmap {state['steps']}
    you are currently on the topic {current_topic}
    generate a test on the current topic
    '''
    test = structred_llm.invoke(prompt)
    print(test)
    state['test'] = test.questions
    print(state)
    state['pass_score'] = test.pass_score
    return state
    
def submit_test(state:State):
    answers = state['user_answers']
    questions = state['test']
    print(answers)
    score = 0
    for i, question  in enumerate(questions):
        if question.correct_option == answers[i]:
            score+= question.score
    if score > state['pass_score']:
        state['passed'] =  True 
    else:
        state['passed'] =  False

    return state

def check_test_passed(state: State):
    if state['passed']:
        return 'passed'
    else:
        return 'not_passed'

def show_next_question(state: State):
    
    if state['current_step'] < len(state['steps']):
        state['current_step'] += 1
    return state


graph = StateGraph(State)

graph.add_node("entry", entry_node)
graph.add_node( "generate_roadmap" , generate_roadmap)
graph.add_node("generate_test", generate_test)
graph.add_node("submit_test", submit_test)
graph.add_node("show_next_question", show_next_question)


graph.set_entry_point( "entry")


graph.add_conditional_edges(
    "entry",
    router , 
    {
        "generate_roadmap": "generate_roadmap",
        "generate_test": "generate_test",  
        "submit_test": "submit_test" 
    }
)


graph.add_edge( "generate_roadmap" , "show_next_question")
graph.add_edge("show_next_question", END)
graph.add_edge("generate_test", END)

graph.add_conditional_edges(
    "submit_test" , 
    check_test_passed , 
    {
        "passed": "show_next_question",
        "not_passed" : END
    }
)

graph.add_conditional_edges


state = {
    "action": "generate_roadmap",
    "steps": [],
    "topic": "python",
    "days": 14,
    "current_step": 0
}

app =  graph.compile()

# state = app.invoke( state)

if __name__ == "__main__":

    while True:
        print('''
        (1) generate test (2) take test
        ''')

        command = input(">>>")
        if command == "1":
            print("generating roadmap")
            state['action'] = 'generate_roadmap'
            state = app.invoke(state)
            for step in state['steps']:
                print(step)
            print('current_topic', state['steps'][state['current_step']])
        elif command == "2":
            print("generating test")
            state['action'] = 'generate_test'
            state = app.invoke(state)
            answers = []
            print(state)
            for question in state['test']:
                answer = int(input(question))
                answers.append(answer)
                state['answers'] =  answers
            print('test completed')
            print('evaluating')

            state['action'] = 'submit_test'
            state['user_answers'] = answers
            state = app.invoke(state)
            if state['passed']:
                print('you passed')
            else:
                print('you failed')
            print('next topic', state['steps'][state['current_step']])

                


