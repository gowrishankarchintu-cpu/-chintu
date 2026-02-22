import os
from pyexpat.errors import messages
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pymongo import MongoClient, response
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import PlainTextResponse

load_dotenv()
groq_api=os.getenv("GROQ_KEY")
mongo_uri=os.getenv("MONGO_URI")

client=MongoClient(mongo_uri)
db=client["chat_bot_dev_sub"]
collection=db["users"]

app = FastAPI(docs_url="/")

class ChatRequest(BaseModel):
    user_id: str
    question: str  

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True
)

prompt=ChatPromptTemplate.from_messages([
    ("system",
 "You are a study bot. Answer ONLY the user's question directly and concisely. "
 "Do not add unrelated topics. Provide clear explanations."),
    ("placeholder","{history}"),
    ("human","{question}")
    ])

llm=ChatGroq(api_key=groq_api,model="openai/gpt-oss-20b")
chain=prompt | llm

def get_history(user_id):
    chats=collection.find({"user_id":user_id}).sort("timestamp",1)
    history=[]

    for item in chats:
        role=item["role"]
        message=item["message"]
        history.append((role,message))
    return history

@app.get("/")
def home():
    return {"message":"Welcome to Study Bot"}


@app.post("/chat")
def chat(request:ChatRequest):
    user_id=request.user_id
    question=request.question

    history=get_history(user_id)
    response=chain.invoke({"history":history,"question":request.question})

    response_text=response.content.strip()
    collection.insert_one({
        "user_id":user_id,
        "role":"human",
        "message":question,
        "timestamp":datetime.now(timezone.utc)
    })

    collection.insert_one({
        "user_id":user_id,
        "role":"assistant",
        "message":response_text,
        "timestamp":datetime.now(timezone.utc)
    })

    return PlainTextResponse(response_text)