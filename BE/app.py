from function import scoring_embedder, semantic_search, connect_watsonx_llm, get_upcoming_holidays, get_leave_days
from prompt_template import prompt_gen
import traceback
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import json
import time
from typing import Optional, Dict, Any

app = FastAPI()
model_id_llm = 'meta-llama/llama-3-3-70b-instruct'
model_llm = connect_watsonx_llm(model_id_llm)

class UserQuery(BaseModel):
    user_query: str

class GenerationInput(BaseModel):
    question: str
    relevant_documents: str

@app.post('/get_upcoming_holidays')
def query_upcoming_holidays():
    results = {"results": get_upcoming_holidays()}
    return results

@app.post('/get_leave_days')
def query_leave_days():
    results = {"results": get_leave_days()}
    return results

@app.post('/finding_documents')
def finding_documents(query: UserQuery):
    question = query.user_query
    relevant_documents = semantic_search(question, 5, "hr-policy-index")
    start_time = time.time()
    print("THE TIME TAKEN", time.time() - start_time)
    results = {"relevant_docs": relevant_documents}
    return JSONResponse(content=results)

def generate_stream(question, relevant_documents, model_llm=model_llm):
    print(question)
    print(relevant_documents)
    system_prompt, user_prompt = prompt_gen(question, relevant_documents)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    try:
        for response in model_llm.chat_stream(messages):
            if response['choices']:
                yield f'data: {json.dumps({"results": [{"generated_text": response["choices"][0]["delta"].get("content", "")}]})}\n\n'
            else:
                print("ERROR: Received empty or unexpected response:", response)
    except Exception as e:
        error_message = {"error": "Exception occurred", "details": str(e)}
        print("ERROR: ", error_message)
        yield f'data: {json.dumps(error_message)}\n\n'

@app.post('/generation_stream')
def stream(data: GenerationInput):
    return StreamingResponse(
        generate_stream(question=data.question, relevant_documents=data.relevant_documents),
        media_type='text/event-stream'
    )

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)