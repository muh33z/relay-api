from fastapi import FastAPI

app = FastAPI(
    title='Relay API',
    description='Link sharing'
)

@app.get('/')
async def root():
    return {'message': 'Welcome to Relay API'}