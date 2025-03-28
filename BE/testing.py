from function import scoring_embedder, semantic_search, connect_watsonx_llm, get_upcoming_holidays, get_leave_days
from prompt_template import prompt_gen
import traceback
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import json
import time
from typing import List, Dict, Any
import asyncio

app = FastAPI()
model_id_llm = 'meta-llama/llama-3-3-70b-instruct'
model_llm = connect_watsonx_llm(model_id_llm)

class UserQuery(BaseModel):
    user_query: str

class GenerationInput(BaseModel):
    input: str

@app.post('/get_upcoming_holidays')
async def query_upcoming_holidays():
    """Get upcoming holidays asynchronously"""
    # Run the synchronous function in a thread to avoid blocking
    results = {"results": await asyncio.to_thread(get_upcoming_holidays)}
    return results

@app.post('/get_leave_days')
async def query_leave_days():
    """Get leave days asynchronously"""
    # Run the synchronous function in a thread to avoid blocking
    results = {"results": await asyncio.to_thread(get_leave_days)}
    return results

@app.post('/finding_documents')
async def finding_documents(query: UserQuery):
    """Find relevant documents asynchronously"""
    question = query.user_query
    
    # Run semantic search in a separate thread
    relevant_documents = await asyncio.to_thread(
        semantic_search, question, 5, "hr-policy-index"
    )
    
    # Generate prompt in a separate thread
    prompt = await asyncio.to_thread(
        prompt_gen, question, relevant_documents
    )
    
    print(prompt)
    start_time = time.time()
    print("THE TIME TAKEN", time.time() - start_time)
    results = {"prompt": prompt, "relevant_docs": relevant_documents}
    return JSONResponse(content=results)

async def generate_stream_async(input, model_llm=model_llm):
    """Asynchronous generator for streaming responses"""
    print("INPUT", input)
    try:
        # Create a generator in a separate thread
        generator = await asyncio.to_thread(
            lambda: model_llm.generate_text_stream(input)
        )
        
        # Iterate through responses
        for response in generator:
            if response:
                # Yield control back to the event loop between iterations
                yield f'data: {json.dumps({"results": [{"generated_text": response}]})}\n\n'
                await asyncio.sleep(0)  # Allow other tasks to run
            else:
                print("ERROR: Received empty or unexpected response:", response)
    except Exception as e:
        error_message = {"error": "Exception occurred", "details": str(e)}
        print("ERROR: ", error_message)
        yield f'data: {json.dumps(error_message)}\n\n'

@app.post('/generation_stream')
async def stream(data: GenerationInput):
    """Stream generation results asynchronously"""
    return StreamingResponse(
        generate_stream_async(input=data.input),
        media_type='text/event-stream'
    )

# Health check endpoint
@app.get('/health')
async def health_check():
    """Simple health check endpoint"""
    return {"status": "healthy"}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)