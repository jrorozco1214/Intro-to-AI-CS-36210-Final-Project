import util.clean as clean
import util.read as read
import util.risk as risk

text = read.read_txt(r"test_data\test3.txt")
text = clean.remove_filler_words(text.lower())
cleaned_text = clean.turnToRoot(text)

score, matches = risk.score_text(cleaned_text)

print("Risk Score:", score)

for phrase, weight in matches:
    print(f"Found: {phrase}")

