import spacy

#clean will put it into lowercase and remove all the 

nlp = spacy.load("en_core_web_sm")

def remove_filler_words(text): #remove the
    newText = nlp(text)

    return " ".join(word.text for word in newText if not word.is_stop)

def turnToRoot(text): #turn ran into one root such as run 
    newText = nlp(text)

    return " ".join(word.lemma_ for word in newText)