import util.clean as clean
import util.read as read
import util.risk as risk


print("Executing")

def testRun(fileText):
    #text = read.read_txt(filePath)
    text = clean.remove_filler_words(fileText.lower())
    cleaned_text = clean.turnToRoot(text)

    score, matches = risk.score_text(cleaned_text)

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
    

if __name__ == "__main__":

    print("about to enter teh function")
    #createGui()