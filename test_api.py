import requests

queries = [
    "I noticed files getting renamed to .locked and my wallpaper was changed asking for bitcoin",
    "encrypts data and demands ransom payment ransomware"
]

for query in queries:
    print(f"--- QUERY: {query} ---")
    res = requests.post(
        'http://localhost:8000/api/v1/search/techniques',
        json={
            'query': query,
            'top_k': 3
        }
    )

    for r in res.json():
        print(f"Score: {r['similarity_score']:.2f} - {r['technique']['name']} ({r['technique'].get('external_references', [{}])[0].get('external_id', 'N/A')})")
    print()
