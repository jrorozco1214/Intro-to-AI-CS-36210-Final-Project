import os

import util.clean as clean
import util.read as read
import util.risk as risk

def testRun(fileText):
    #text = read.read_txt(filePath)
    text = clean.clean_text(fileText.lower())
    #cleaned_text = clean.turnToRoot(text)

    #print(text)

    score, matches = risk.score_text(text)

    print("Risk Score:", score)

    for phrase, weight in matches:
        print(f"Found: {phrase}")

def checkFilePath(filePath):

    print(type(filePath))

    cleanedFilePath = filePath.strip('"').strip("'")

    if os.path.isfile(cleanedFilePath):
        print("File is valid")

        testRun(cleanedFilePath)
    else:
        print("File does not exist, please try again")

def test(event):

    print(event.data)
    print("Made it to test")