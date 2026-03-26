#!/usr/bin/env python3
"""
Upload PDFs to GCS and import them into Vertex AI Search datastore.
This script automates the document pipeline for Betty's Bird Boutique.
"""

import os
import time
from pathlib import Path
from google.cloud import storage
from google.cloud import discoveryengine_v1 as discoveryengine
from dotenv import load_dotenv

load_dotenv()

# Configuration from environment
PROJECT_ID = os.getenv("PROJECT_ID")
BUCKET_NAME = "data_bucket_gcp"
DATASTORE_ID = os.getenv("DATASTORE_ID")
LOCATION = os.getenv("DATASTORE_LOCATION")
DOCS_DIR = Path("starter/docs")

def upload_pdfs_to_gcs():
    """Upload all PDFs from starter/docs to GCS bucket."""
    print(f"\n📤 Uploading PDFs to gs://{BUCKET_NAME}/...")

    # Initialize GCS client
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)

    # Get all PDF files
    pdf_files = list(DOCS_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"❌ No PDF files found in {DOCS_DIR}")
        return False

    print(f"Found {len(pdf_files)} PDF files to upload:")
    for pdf_file in pdf_files:
        print(f"  - {pdf_file.name}")

    # Upload each PDF
    uploaded = []
    for pdf_file in pdf_files:
        blob = bucket.blob(pdf_file.name)

        # Check if already exists
        if blob.exists():
            print(f"  ⏭️  {pdf_file.name} already exists, skipping...")
        else:
            blob.upload_from_filename(str(pdf_file))
            print(f"  ✅ Uploaded {pdf_file.name}")

        uploaded.append(pdf_file.name)

    print(f"\n✅ Upload complete! {len(uploaded)} files in gs://{BUCKET_NAME}/")
    return True

def import_documents_to_datastore():
    """Import documents from GCS into Vertex AI Search datastore."""
    print(f"\n📥 Importing documents into Vertex AI Search datastore...")

    # Initialize Discovery Engine client
    client = discoveryengine.DocumentServiceClient()

    # Construct the parent path
    parent = f"projects/{PROJECT_ID}/locations/{LOCATION}/collections/default_collection/dataStores/{DATASTORE_ID}/branches/default_branch"

    print(f"Parent path: {parent}")
    print(f"GCS source: gs://{BUCKET_NAME}/*.pdf")

    # Create import request
    request = discoveryengine.ImportDocumentsRequest(
        parent=parent,
        gcs_source=discoveryengine.GcsSource(
            input_uris=[f"gs://{BUCKET_NAME}/*.pdf"],
            data_schema="content"
        ),
        reconciliation_mode=discoveryengine.ImportDocumentsRequest.ReconciliationMode.INCREMENTAL,
    )

    # Execute import (this is async)
    operation = client.import_documents(request=request)

    print(f"✅ Import operation started: {operation.operation.name}")
    print(f"\n⏳ Waiting for import to complete (this may take 5-30 minutes)...")
    print(f"   You can check status in GCP Console or wait here...")

    try:
        # Wait for operation to complete (with timeout)
        result = operation.result(timeout=1800)  # 30 minute timeout
        print(f"\n✅ Import completed successfully!")
        return True
    except Exception as e:
        print(f"\n⚠️  Import operation initiated but couldn't wait for completion: {e}")
        print(f"   Check the GCP Console to verify import status.")
        print(f"   URL: https://console.cloud.google.com/gen-app-builder/data-stores/{DATASTORE_ID}?project={PROJECT_ID}")
        return True

def verify_datastore():
    """Verify documents are in the datastore."""
    print(f"\n🔍 Verifying datastore contents...")

    try:
        # List documents
        client = discoveryengine.DocumentServiceClient()
        parent = f"projects/{PROJECT_ID}/locations/{LOCATION}/collections/default_collection/dataStores/{DATASTORE_ID}/branches/default_branch"

        request = discoveryengine.ListDocumentsRequest(parent=parent)
        page_result = client.list_documents(request=request)

        docs = list(page_result)
        if docs:
            print(f"✅ Found {len(docs)} documents in datastore:")
            for doc in docs[:5]:  # Show first 5
                print(f"  - {doc.name.split('/')[-1]}")
            if len(docs) > 5:
                print(f"  ... and {len(docs) - 5} more")
        else:
            print(f"⚠️  No documents found yet. Import may still be processing.")

        return len(docs) > 0
    except Exception as e:
        print(f"⚠️  Could not verify documents: {e}")
        return False

def main():
    """Main pipeline execution."""
    print("=" * 70)
    print("📚 Betty's Bird Boutique - Document Import Pipeline")
    print("=" * 70)

    # Verify configuration
    print(f"\n🔧 Configuration:")
    print(f"  Project ID: {PROJECT_ID}")
    print(f"  Bucket: {BUCKET_NAME}")
    print(f"  Datastore ID: {DATASTORE_ID}")
    print(f"  Location: {LOCATION}")
    print(f"  Docs directory: {DOCS_DIR}")

    if not all([PROJECT_ID, DATASTORE_ID, LOCATION]):
        print("\n❌ Missing required environment variables!")
        print("   Make sure .env file has PROJECT_ID, DATASTORE_ID, and DATASTORE_LOCATION")
        return False

    if not DOCS_DIR.exists():
        print(f"\n❌ Docs directory not found: {DOCS_DIR}")
        return False

    # Step 1: Upload PDFs to GCS
    if not upload_pdfs_to_gcs():
        return False

    # Step 2: Import documents to datastore
    if not import_documents_to_datastore():
        return False

    # Step 3: Wait a bit and verify
    print(f"\n⏳ Waiting 30 seconds before verification...")
    time.sleep(30)
    verify_datastore()

    print("\n" + "=" * 70)
    print("✅ Pipeline complete!")
    print("=" * 70)
    print("\n📝 Next steps:")
    print("  1. Wait 10-30 minutes for indexing to complete")
    print("  2. Check GCP Console to verify documents are indexed")
    print(f"     URL: https://console.cloud.google.com/gen-app-builder/data-stores/{DATASTORE_ID}?project={PROJECT_ID}")
    print("  3. Restart your ADK web server")
    print("  4. Test the agent with the 5 required questions")

    return True

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
