from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from test_run import testRun
from Main import main


app = Flask(__name__)

CORS(app)

@app.route("/uploadfile", methods = ["POST"])
def upload_file():

    #here is where the file is from the frontend
    file = request.files['file']

    print(file)

    # #here is the file being turned into text already and will then be pased to test run or which ever function
    text = file.read().decode("utf-8")


    results = main(text)

    print(results)

    headers = []
    groupedClauses = []
    resultPhrases = []

    insideGroupedClauses = False

    for i in range(len(results)):

        if i < 6:
            headers.append(results[i])

        elif "Grouped Malicious Clause Findings:" in results[i]:
            insideGroupedClauses = True
            groupedClauses.append(results[i])

        elif insideGroupedClauses:
            if "----------------------------------------------------" in results[i]:
                insideGroupedClauses = False
            else:
                groupedClauses.append(results[i])
        else:
            resultPhrases.append(results[i])
            

    print("The header is: ")
    print(headers, '\n')
    print(resultPhrases, '\n', '\n')
    print(groupedClauses)
    

    # #the function call to pass the text
    # resultingTuple = testRun(text)

    # print("The resulting tuple is ")
    # print(resultingTuple)

    # #converting to a list to be serializable
    # convertedDate = [list(item) for item in resultingTuple]

    # return jsonify({"Found Words": convertedDate})
    return jsonify({"Headers of Results": headers,
                    "Grouped Clauses": groupedClauses,
                    "Found Words": resultPhrases})

if __name__ == "__main__":
    app.run(debug=True)