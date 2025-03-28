from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from sentence_transformers import SentenceTransformer

app = FastAPI()
model_name = 'Snowflake/snowflake-arctic-embed-l-v2.0'
model = SentenceTransformer(model_name)

class TextInput(BaseModel):
    sentence: List[str]

class TextOutput(BaseModel):
    predictions: List[dict]

@app.post("/sentence_embedding_v1", response_model=TextOutput)
async def sentence_embedding_v1(data: TextInput):
    try:
        sentences = data.sentence
        
        # Run CPU-intensive model inference in a threadpool to avoid blocking the event loop
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        loop = asyncio.get_running_loop()
        with ThreadPoolExecutor() as pool:
            embeddings = await loop.run_in_executor(pool, lambda: model.encode(sentences))
        
        return {
            'predictions': [
                {
                    'fields': ['sentence', 'embedding'],
                    'values': [[sentence, embedding.tolist()] for sentence, embedding in zip(sentences, embeddings)]
                }
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8080)