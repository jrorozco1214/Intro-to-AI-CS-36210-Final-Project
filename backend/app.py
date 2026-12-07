from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from test_run import testRun


app = Flask(__name__)

CORS(app)

@app.route("/uploadfile", methods = ["POST"])
def upload_file():

    #here is where the file is from the frontend
    file = request.files['file']

    #here is the file being turned into text already and will then be pased to test run or which ever function
    text = file.read().decode("utf-8")

    #the function call to pass the text
    resultingTuple = testRun(text)

    print("The resulting tuple is ")
    print(resultingTuple)

    #converting to a list to be serializable
    convertedDate = [list(item) for item in resultingTuple]

    return jsonify({"Found Words": convertedDate})

if __name__ == "__main__":
    app.run(debug=True)