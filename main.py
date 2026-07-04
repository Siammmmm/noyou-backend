from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import asynccontextmanager
from dictionary import load_dictionary, lookup_pinyin, has_tone_marks

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dictionary()
    yield

app = FastAPI(lifespan=lifespan)

class PinyinRequest(BaseModel):
    pinyin: str
    language: str

@app.get("/")
def home():
    return {"message": "Noyou API is running! 🎉"}

@app.post("/get-meaning")
def get_meaning(request: PinyinRequest):
    pinyin = request.pinyin.strip()

    if not has_tone_marks(pinyin):
        return {"error": "Please use correct tone-marked pinyin"}

    results = lookup_pinyin(pinyin)

    if not results:
        return {"error": "No matching entry found"}

    if len(results) == 1:
        return {
            "pinyin": pinyin,
            "hanzi": results[0]["hanzi"],
            "meaning": results[0]["meaning"]
        }
    else:
        return {
            "pinyin": pinyin,
            "suggestions": results
        }