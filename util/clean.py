import spacy

nlp = spacy.load("en_core_web_sm")

def remove_filler_words(text):
    newText = nlp(text)

    return " ".join(word.text for word in newText if not word.is_stop)

def turnToRoot(text):
    newText = nlp(text)

    return " ".join(word.lemma_ for word in newText)