

Target = {
    "automatic renewal": 5,
    "binding arbitration": 5,
    "waive right": 5,
    "third party": 4,
    "sell information": 5,
    "sell personal information": 5,
    "share information": 4,
    "share personal information": 4,
    "collect personal information": 3,
    "without notice": 4,
    "sole discretion": 4,
    "not liable": 3,
    "limitation of liability": 4,
    "indemnify": 5,
    "terminate account": 3,
    "modify agreement": 4,
    "class action waiver": 5,
    "forfeit": 4,
    "track": 4,
    "perpetual": 3,
    "exclusive jurisdiction": 4,
    "arbitration": 3,
    "mandatory arbitration": 3,
    "binding arbitration": 3,
    "automatic renewal" : 3,
    "auto-renewal" : 3,
    "recurring billing" : 3,
    "subscription fee" : 2,
    "charged automatically" : 3,
    "payment authorization" : 3
} #will read this text and give you a score
#can be whole phrasees

def score_text(text):
    matches = []
    score = 0

    for phrase, weight in Target.items():
        if phrase in text:
            matches.append((phrase, weight))
            score += weight

    return score, matches