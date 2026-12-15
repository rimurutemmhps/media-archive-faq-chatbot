import csv
from collections import Counter
from pathlib import Path

from faq_engine import FAQEngine

BASE_DIR = Path(__file__).resolve().parent
TEST_FILE = BASE_DIR / "benchmark_cases.csv"
OUTPUT_FILE = BASE_DIR / "benchmark_results.csv"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def main():
    tests = read_csv(TEST_FILE)
    engine = FAQEngine()

    faq_by_id = {
        item["source_id"]: item
        for item in engine.faq
    }

    results = []

    for test in tests:
        expected_id = test["expected_source_id"].strip()
        result = engine.answer(test["question"])

        actual_id = result["source_id"] or "NONE"

        if expected_id == "NONE":
            expected_answer = (
                "Sorry, I don't have information about that question."
            )
        else:
            expected_answer = faq_by_id[expected_id]["answer"]

        passed = int(actual_id == expected_id)

        if passed:
            explanation = "Correct FAQ match or appropriate refusal."
        elif actual_id == "NONE":
            explanation = "The chatbot rejected a supported question."
        elif expected_id == "NONE":
            explanation = "The chatbot answered an unsupported question."
        else:
            explanation = (
                f"Expected {expected_id}, but retrieved {actual_id}."
            )

        row = {
            "test_id": test["test_id"],
            "group": test["group"],
            "question": test["question"],
            "expected_source_id": expected_id,
            "expected_answer": expected_answer,
            "actual_source_id": actual_id,
            "actual_answer": result["answer"],
            "similarity": result["similarity"],
            "score": passed,
            "explanation": explanation,
        }

        results.append(row)

        status = "PASS" if passed else "FAIL"
        print(
            f"{test['test_id']} [{test['group']}] "
            f"{status} | Expected: {expected_id} "
            f"| Actual: {actual_id} "
            f"| Similarity: {result['similarity']:.4f}"
        )

    with open(
        OUTPUT_FILE, "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )
        writer.writeheader()
        writer.writerows(results)

    counts = Counter(row["group"] for row in results)

    print("\nBENCHMARK SUMMARY")

    for group in ("direct", "paraphrased", "noisy", "unanswerable"):
        passed = sum(
            row["score"]
            for row in results
            if row["group"] == group
        )
        print(f"{group}: {passed}/{counts[group]}")

    total = sum(row["score"] for row in results)

    print(f"\nTOTAL: {total}/{len(results)}")
    print(f"Accuracy: {total / len(results):.2%}")
    print(f"Results saved to: {OUTPUT_FILE.name}")


if __name__ == "__main__":
    main()
