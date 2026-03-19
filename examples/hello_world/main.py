# examples/hello_world/main.py
"""
Hello World Example
"""

from pyapifw import ServiceRunner, get_context

# Create application
app = ServiceRunner.from_config()

@app.on_startup
async def on_startup():
    print("✅ Application started!")

@app.on_shutdown
async def on_shutdown():
    print("👋 Application shutting down...")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
