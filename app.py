from flask import Flask, render_template, request, send_file
from nltk.corpus import wordnet as wn
from deep_translator import MyMemoryTranslator
from gtts import gTTS
import os
import webbrowser
import threading

app = Flask(__name__)

translator = MyMemoryTranslator(source="english", target="hindi")


def hindi_meaning(word):
    try:
        return translator.translate(word)
    except Exception as e:
        print("Translation Error:", e)
        return "Hindi meaning unavailable"


def generate_audio(word):
    os.makedirs("static", exist_ok=True)
    tts = gTTS(text=word, lang="en")
    tts.save("static/pronunciation.mp3")


def get_dictionary(word):
    meaning = []
    synonyms = set()
    antonyms = set()
    examples = []

    synsets = wn.synsets(word.lower())

    for syn in synsets:
        meaning.append(syn.definition())

        for example in syn.examples():
            examples.append(example)

        for lemma in syn.lemmas():
            synonyms.add(lemma.name().replace("_", " "))

            for ant in lemma.antonyms():
                antonyms.add(ant.name().replace("_", " "))

    return {
        "meaning": meaning,
        "hindi": hindi_meaning(word),
        "synonyms": list(synonyms),
        "antonyms": list(antonyms),
        "examples": examples
    }


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    word = ""

    if request.method == "POST":
        word = request.form.get("word", "").strip()

        if word:
            result = get_dictionary(word)

    return render_template("index.html", result=result, word=word)


@app.route("/pronunciation/<word>")
def pronunciation(word):
    generate_audio(word)
    return send_file("static/pronunciation.mp3", mimetype="audio/mpeg")


if __name__ == "__main__":
    threading.Timer(
        1.5,
        lambda: webbrowser.open("http://127.0.0.1:5000")
    ).start()

    app.run(debug=True)
