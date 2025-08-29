import streamlit as st
from backend import workflow
import uuid
from langchain_core.messages import HumanMessage


def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    st.session_state['message_history']=[]
    add_thread(thread_id)

def add_thread(thread):
    if thread not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread) 

def load_conversation(thread_id):
    state = workflow.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])


if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]
    st.rerun()

if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()
    

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads']=[]
    
if st.session_state['thread_id'] not in st.session_state['chat_threads']:
    st.session_state['chat_threads'].append(st.session_state['thread_id'])

user_input=st.chat_input("Input Here")

for mess in st.session_state['message_history']:
    with st.chat_message(mess['role']):
        st.text(mess['content'])


if user_input:  
    config={'configurable':{'thread_id':st.session_state['thread_id']}}

    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)

    

    with st.chat_message('ai'):
        
        ai_message=st.write_stream(
            message_chunk.content for message_chunk,metadata in workflow.stream(
                {'messages':HumanMessage(content=user_input)},config=config,stream_mode='messages'))
    st.session_state['message_history'].append({'role':'ai','content':ai_message})


st.sidebar.title("LangGraph Chatbot")
if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_threads']:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages=load_conversation(thread_id)

        temp_message=[]

        for msg in messages:
            if isinstance(msg,HumanMessage):
                role='user'
            else:
                role='ai'
            temp_message.append({'role':role,'content':msg.content})

        st.session_state['message_history']=temp_message
        st.rerun()
