import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routes import chat,portfolio
from fastapi.middleware.cors import CORSMiddleware
from app.services.database import initialize_database
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from app.services.rate_limiter import limiter
from contextlib import asynccontextmanager
from app.routes import resume
from app.routes import contact

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(
    title="AI Portfolio Assistant",
    description="An AI-powered personal portfolio chatbot",
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[
#         origin.strip()
#         for origin in os.getenv(
#             "FRONTEND_URL",
#             "http://localhost:5173"
#         ).split(",")
#         if origin.strip()
#     ],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://ai-portfolio-assistant-zbhe.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


#registe chat router
app.include_router(chat.router)
app.include_router(portfolio.router)
app.include_router(resume.router)
app.include_router(contact.router)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

#exception handling
@app.exception_handler(RuntimeError)
async def runtime_error_handler(
    request: Request,
    exc: RuntimeError
):

    return JSONResponse(
        status_code=500,
        content={
            "error": str(exc),
            "status": "Internal Server Error"
        }
    )

#first api endpoint
@app.get("/")

def home():
    return{
        "message":"Welcome to AI portfolio assisstant",
        "status":"backend is running successfully"
    }
