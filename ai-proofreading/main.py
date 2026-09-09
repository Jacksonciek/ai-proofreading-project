
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_cors import CORS

from routes.proofread_route import proofread_routes
app = Flask(__name__)

# Enable CORS for all routes
CORS(app)

# Register routes
app.register_blueprint(proofread_routes, url_prefix="/api")

if __name__ == "__main__":
    app.run(port=8000, debug=True)