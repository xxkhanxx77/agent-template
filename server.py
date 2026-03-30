""" Fast API server"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from lib.common.logger import logger
from lib.common.config import config
from api.router import api_router

import uvicorn
app = FastAPI()

@app.get("/")
async def root():
    """ application manager for start app and shutdown"""


    return {"message" : "hello"}

@asynccontextmanager
async def lifespan(app : FastAPI):
    logger.info("✅ Application startup complete")

    logger.info("server is runing.")
    yield
    logger.info('server is shutdown')


def create_app()-> FastAPI:
    """ Create and return FAST API instance"""

    app = FastAPI(lifespan=lifespan)


    app.include_router(api_router)

    return app


app = create_app()
if __name__ == "__main__":
    uvicorn.run(app, host=config['server']['host'], port=config['server']['port'])
