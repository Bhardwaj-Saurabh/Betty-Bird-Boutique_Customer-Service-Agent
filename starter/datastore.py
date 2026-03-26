from google.api_core.client_options import ClientOptions
from google.cloud import discoveryengine_v1 as discoveryengine

# Definition of a tool that accesses a Vertex AI Search Datastore

#
# This is based on code provided by Google at
# https://cloud.google.com/generative-ai-app-builder/docs/samples/genappbuilder-search
#
# The object definitions aren't available to all IDEs because of Google's ProtoBuf
# implementation, so the IDE may generate a warning, but work fine. I've used
# dicts here instead, but indicated the Class that could be used instead.
# You can see the definitions at
# https://cloud.google.com/python/docs/reference/discoveryengine/latest/google.cloud.discoveryengine_v1.types
#
def search(
    project_id: str,
    location: str,
    engine_id: str,
    search_query: str,
    datastore_id: str = None,
) -> list[str]:
  #  For more information, refer to:
  # https://cloud.google.com/generative-ai-app-builder/docs/locations#specify_a_multi-region_for_your_data_store
  client_options = (
    ClientOptions(api_endpoint=f"{location}-discoveryengine.googleapis.com")
    if location != "global"
    else None
  )

  # Create a client
  client = discoveryengine.SearchServiceClient(client_options=client_options)

  # The full resource name of the search app serving config
  # Use datastore path if datastore_id is provided, otherwise use engine path
  if datastore_id:
    serving_config = f"projects/{project_id}/locations/{location}/collections/default_collection/dataStores/{datastore_id}/servingConfigs/default_config"
  else:
    serving_config = f"projects/{project_id}/locations/{location}/collections/default_collection/engines/{engine_id}/servingConfigs/default_config"

  # discoveryengine.SearchRequest
  request = {
    "serving_config": serving_config,
    "query": search_query,
    "page_size": 5,
    # Enable extractive answers for better results
    "content_search_spec": {
      "extractive_content_spec": {
        "max_extractive_answer_count": 3,
        "max_extractive_segment_count": 3,
      },
      "snippet_spec": {
        "return_snippet": True,
      },
      "summary_spec": {
        "summary_result_count": 3,
        "include_citations": True,
      }
    }
  }

  page_result = client.search(request)

  # Format and return the results
  results = []
  for response in page_result:
    # Get document info
    doc_name = response.document.derived_struct_data.get("title", "Unknown Document")

    # Get extractive answers if available
    if hasattr(response.document, 'derived_struct_data'):
      data = response.document.derived_struct_data

      # Try to get snippets or extractive answers
      if "extractive_answers" in data:
        for answer in data["extractive_answers"]:
          results.append(f"From {doc_name}: {answer.get('content', '')}")
      elif "snippets" in data:
        for snippet in data["snippets"]:
          results.append(f"From {doc_name}: {snippet.get('snippet', '')}")
      elif "link" in data:
        results.append(f"Found in: {doc_name}")

  return results if results else ["No relevant information found in our documents."]


def search_store_documents(query: str) -> str:
  """
  Tool function to search Betty's Bird Boutique documents.

  Args:
    query: The search question to answer from store documents

  Returns:
    Formatted search results from the datastore
  """
  import os
  from dotenv import load_dotenv

  print(f"\n🔍 DEBUG: search_store_documents called with query: {query}")

  load_dotenv(override=True)

  # Try DATASTORE_PROJECT_ID first, fallback to PROJECT_ID
  project_id = os.getenv("DATASTORE_PROJECT_ID") or os.getenv("PROJECT_ID")
  # Vertex AI Search apps are often in 'global' location
  location = os.getenv("DATASTORE_LOCATION") or os.getenv("LOCATION")
  engine_id = os.getenv("DATASTORE_ENGINE_ID")
  datastore_id = os.getenv("DATASTORE_ID")

  print(f"🔍 DEBUG: Config - Project: {project_id}, Location: {location}, Datastore: {datastore_id}")

  try:
    results = search(project_id, location, engine_id, query, datastore_id)
    print(f"✅ DEBUG: Found {len(results)} results")
    # Format results as a single string
    return "\n\n".join(results)
  except Exception as e:
    error_msg = f"Error searching datastore: {str(e)}"
    print(f"❌ DEBUG: {error_msg}")
    return error_msg