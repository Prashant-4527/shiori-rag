from fugashi import Tagger
from sudachipy import dictionary, tokenizer

sentences = [
    "国家公務員制度について説明します。",
    "日本の国際貿易政策は重要です。",
    "附属機関の役割を説明します。",
    "企業が海外市場に進出しました。",
    "国際経済協力を推進します。",
]

# Initialize Sudachi
sudachi = dictionary.Dictionary().create()

# Initialize fugashi
fugashi = Tagger()

modes = {
    "A": tokenizer.Tokenizer.SplitMode.A,
    "B": tokenizer.Tokenizer.SplitMode.B,
    "C": tokenizer.Tokenizer.SplitMode.C,
}

for sentence in sentences:
    print("\n" + "=" * 70)
    print("SENTENCE:", sentence)

    # Compare Sudachi split modes
    for name, mode in modes.items():
        morphemes = sudachi.tokenize(sentence, mode)

        print(f"\nSudachi Mode {name}")
        print("Tokens:", [m.surface() for m in morphemes])
        print("Token count:", len(morphemes))

        print("Forms:")
        for m in morphemes:
            print(
                f"  Surface: {m.surface():<12}"
                f" Dictionary: {m.dictionary_form():<12}"
                f" Normalized: {m.normalized_form()}"
            )

    # Compare fugashi
    words = list(fugashi(sentence))

    print("\nFugashi + UniDic")
    print("Tokens:", [word.surface for word in words])
    print("Token count:", len(words))

    for word in words:
        print(" ", word.surface, word.feature.lemma, word.pos)
