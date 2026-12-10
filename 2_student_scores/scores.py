"""Fetch student scores from an API, compute the average, draw a bar chart."""
import argparse
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests


def fetch_scores(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    valid = []
    for row in resp.json():
        score = row.get("score")
        if row.get("name") and isinstance(score, (int, float)) and 0 <= score <= 100:
            valid.append((row["name"], score))
        else:
            print(f"Skipped bad record: {row}")
    return valid


def plot(scores, average, outfile):
    names, values = zip(*sorted(scores, key=lambda s: s[1], reverse=True))
    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, values, color="#3b6ea8")
    plt.bar_label(bars)
    plt.axhline(average, color="#c0392b", linestyle="--", label=f"Average: {average:.2f}")
    plt.ylim(0, 110)
    plt.ylabel("Score")
    plt.title("Student test scores")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outfile, dpi=150)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://raw.githubusercontent.com/Deeyasrivastava/accuknox-assignment/main/2_student_scores/scores.json")
    parser.add_argument("--out", default="scores.png")
    args = parser.parse_args()

    try:
        scores = fetch_scores(args.url)
    except (requests.RequestException, ValueError) as exc:
        sys.exit(f"Could not fetch scores: {exc}")
    if not scores:
        sys.exit("No valid scores returned")

    average = sum(s for _, s in scores) / len(scores)
    print(f"Students: {len(scores)}  Average: {average:.2f}")
    plot(scores, average, args.out)
    print(f"Chart saved to {args.out}")


if __name__ == "__main__":
    main()
