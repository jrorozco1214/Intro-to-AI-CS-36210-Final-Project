import spacy
import re

nlp = spacy.load("en_core_web_sm", disable=["parser"])
MASK_ENTS = {"ORG", "PERSON", "GPE", "LOC", "DATE"}
filler_words = {"company", "user", "party","parties", "agreement",
                 "service", "each", "ai", "business", "partner",
                   "resolve", "name", "video", "parent", "analytic",
                   "businesses", "requires", "require", "extent", "commerce",
                   "device", "google", "fox", "crunchyroll", "discord",
                   "shopify", "docker", "lce","electronic", "organization",
                   "platform", "number", "feature", "image", "usa", "customer",
                   "message", "reference", "references","provider", "taxis","technology",
                   "geeksforgeek", "age", "pay", "engage", "http", "https", "www"}


def clean_text(text):
    text = re.sub(r"\s+", " ", text).strip()
    doc = nlp(text)
    ret = " ".join(
        word.lemma_.lower()
        for word in doc
        if not word.is_punct
        and not word.is_space
        and not word.is_stop
        and not word.like_email
        and not word.like_num
        and not word.like_url
        and word.ent_type_ not in MASK_ENTS 
        and word.lemma_.lower() not in filler_words)
    return ret