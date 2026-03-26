#!/usr/bin/env python3
"""Quick test to verify Vertex AI Search datastore is working."""

import os
from dotenv import load_dotenv
from starter.datastore import search

# Force reload from .env file, overriding any existing environment variables
load_dotenv(override=True)

# Test queries
test_queries = [
    "Who is Betty?",
    "What bird did Betty own?",
    "Thursday hours",
    "store hours",
]

print("=" * 70)
print("Testing Vertex AI Search Datastore")
print("=" * 70)

project_id = os.getenv("DATASTORE_PROJECT_ID") or os.getenv("PROJECT_ID")
location = os.getenv("DATASTORE_LOCATION") or os.getenv("LOCATION")
engine_id = os.getenv("DATASTORE_ENGINE_ID")
datastore_id = os.getenv("DATASTORE_ID")

print(f"\nConfiguration:")
print(f"  Project: {project_id}")
print(f"  Location: {location}")
print(f"  Datastore ID: {datastore_id}")
print(f"  Engine ID: {engine_id}")

for query in test_queries:
    print(f"\n{'=' * 70}")
    print(f"Query: {query}")
    print(f"{'=' * 70}")

    try:
        results = search(project_id, location, engine_id, query, datastore_id)

        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n  Result {i}:")
                print(f"  {result[:200]}..." if len(result) > 200 else f"  {result}")
        else:
            print("❌ No results found")
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "=" * 70)
print("Test complete!")
print("=" * 70)
