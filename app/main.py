from fastapi import FastAPI

app = FastAPI(
    title='Wayfarer API',
    description='Travel Planning Platform',
    version='1.0.0'
)

@app.get('/')
async def root():
    return {
        'message': 'Welcome to Wayfarer!',
        'status': 'success',
    }

@app.get('/health')
async def health_check():
    return {
        'status': 'healthy',
    }