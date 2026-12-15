import os
import csv
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
THRESHOLD = 0.60


def read_csv(filename, required_columns):
    path = BASE_DIR / filename

    with open(path, encoding="utf-8-sig", newline="") as file:
        lines = [line for line in file if line.strip()]

    reader = csv.DictReader(lines, skipinitialspace=True)
    reader.fieldnames = [
        name.strip() for name in (reader.fieldnames or [])
    ]

    missing = set(required_columns) - set(reader.fieldnames)
    if missing:
        raise ValueError(f"{filename}: missing columns {sorted(missing)}")

    rows = []
    for row in reader:
        cleaned = {
            column: (row.get(column) or "").strip()
            for column in required_columns
        }
        if all(cleaned.values()):
            rows.append(cleaned)

    return rows


class FAQEngine:
    def __init__(self):
        self.faq = read_csv(
            "faq.csv",
            ["source_id", "question", "answer", "source"]
        )

        if not self.faq:
            raise ValueError("FAQ dataset is empty.")

        variants = read_csv(
            "faq_variants.csv",
            ["source_id", "variant"]
        )

        self.faq_by_id = {
            item["source_id"]: item for item in self.faq
        }

        questions = []
        self.question_source_ids = []

        for item in self.faq:
            questions.append(item["question"])
            self.question_source_ids.append(item["source_id"])

        for item in variants:
            source_id = item["source_id"]

            if source_id not in self.faq_by_id:
                raise ValueError(f"Unknown Source ID: {source_id}")

            questions.append(item["variant"])
            self.question_source_ids.append(source_id)

        print("Loading sentence embedding model...")

        
        self.model = SentenceTransformer(
            MODEL_NAME,
            local_files_only=os.environ.get("HF_HUB_OFFLINE") == "1"
        )


        self.embeddings = self.model.encode(
            questions,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        print(f"Loaded {len(self.faq)} FAQ entries.")
        print(f"Indexed {len(questions)} question formulations.")

    def answer(self, question):
        question = question.strip()

        if not question:
            return {
                "answer": "Please enter a question.",
                "source_id": None,
                "source": None,
                "similarity": 0.0,
                "supported": False
            }

        query_embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True
        )[0]

        similarities = self.embeddings @ query_embedding

        best_index = int(np.argmax(similarities))
        best_score = float(similarities[best_index])

        if best_score < THRESHOLD:
            return {
                "answer": "Sorry, I don't have information about that question.",
                "source_id": None,
                "source": None,
                "similarity": round(best_score, 4),
                "supported": False
            }

        source_id = self.question_source_ids[best_index]
        match = self.faq_by_id[source_id]

        return {
            "answer": match["answer"],
            "source_id": match["source_id"],
            "source": match["source"],
            "similarity": round(best_score, 4),
            "supported": True
        }


if __name__ == "__main__":
    chatbot = FAQEngine()

    print("\nMedia Archive FAQ Chatbot")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            question = input("You: ")
        except (KeyboardInterrupt, EOFError):
            break

        if question.strip().lower() in {"exit", "quit"}:
            break

        result = chatbot.answer(question)

        print(f"Bot: {result['answer']}")

        if result["source_id"]:
            print(f"Source ID: {result['source_id']}")
            print(f"Source: {result['source']}")

        print(f"Similarity: {result['similarity']:.4f}\n")
