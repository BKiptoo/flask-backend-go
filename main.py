from app import create_app
import os
from dotenv import load_dotenv
from flask_cors import CORS  # Add CORS

load_dotenv()

app = create_app()
CORS(app, resources={r"/api/*": {"origins": "*"}})  # Allow all origins (adjust in config)

# Course content
@app.route("/")
def home():
    return "This api test is working"

if __name__ == '__main__':
    app.run(debug=True)