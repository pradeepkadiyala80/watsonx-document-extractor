from typing import Any
from mcp.server.fastmcp import FastMCP
from starlette.applications import Starlette
from mcp.server.sse import SseServerTransport
from starlette.requests import Request
from starlette.routing import Mount, Route
from mcp.server import Server
from dotenv import load_dotenv

from ibm_watsonx_ai.foundation_models.extractions import TextExtractionsV2, TextExtractionsV2ResultFormats
from ibm_watsonx_ai.metanames import TextExtractionsV2ParametersMetaNames
from ibm_watsonx_ai.helpers import DataConnection, S3Location
from ibm_watsonx_ai import Credentials, APIClient


import uvicorn
import os


from schema import schema

# Initialize FastMCP server for Weather tools (SSE)
mcp = FastMCP("watsonx-extract")

# ------------------------------
# Load environment variables
# ------------------------------
load_dotenv()

LOCATION = os.getenv("LOCATION")
API_KEY = os.getenv("API_KEY")
PROJECT_ID = os.getenv("PROJECT_ID")

COS_ENDPOINT_URL = os.getenv("COS_ENDPOINT_URL")
COS_ACCESS_KEY = os.getenv("COS_ACCESS_KEY")
COS_SECRET_KEY = os.getenv("COS_SECRET_KEY")

BUCKET_NAME_SOURCE = os.getenv("BUCKET_NAME_SOURCE")
BUCKET_NAME_TARGET = os.getenv("BUCKET_NAME_TARGET")
SOURCE_FILE_NAME = os.getenv("SOURCE_FILE_NAME")
TARGET_PATH = os.getenv("TARGET_PATH")

CONNECTION_ASSET_ID = os.getenv("CONNECTION_ASSET_ID", "")

datasource_name = "bluemixcloudobjectstorage"
watsonx_url=f"https://{LOCATION}.ml.cloud.ibm.com"

# ------------------------------
# Helper Functions
# ------------------------------

def initialize_client():
    credentials = Credentials(
        url=watsonx_url,
        api_key=API_KEY
    )
    return APIClient(credentials=credentials, project_id=PROJECT_ID)

def create_cos_connection(client):    

    meta_props = {
        client.connections.ConfigurationMetaNames.NAME: f"Connection to {BUCKET_NAME_SOURCE}",
        client.connections.ConfigurationMetaNames.DATASOURCE_TYPE: client.connections.get_datasource_type_id_by_name(
            datasource_name
        ),
        client.connections.ConfigurationMetaNames.DESCRIPTION: f"Auto-created connection",
        client.connections.ConfigurationMetaNames.PROPERTIES: {
            "bucket": BUCKET_NAME_SOURCE,
            "access_key": COS_ACCESS_KEY,
            "secret_key": COS_SECRET_KEY,
            "url": COS_ENDPOINT_URL,
        },
    }

    connection_details = client.connections.create(meta_props=meta_props)
    connection_asset_id = client.connections.get_id(connection_details)
    print(f"Created new COS connection: {connection_asset_id}")
    return connection_asset_id

def build_data_connections(connection_asset_id, file_name):
    source = DataConnection(
        connection_asset_id=connection_asset_id,
        location=S3Location(bucket=BUCKET_NAME_SOURCE, path=(f"/{file_name}"))
    )
    target = DataConnection(
        connection_asset_id=connection_asset_id,
        location=S3Location(bucket=BUCKET_NAME_TARGET, path=TARGET_PATH)
    )
    return source, target

def get_extraction_parameters():
    return {
        TextExtractionsV2ParametersMetaNames.MODE: "high_quality",
        TextExtractionsV2ParametersMetaNames.OCR_MODE: "enabled",
        TextExtractionsV2ParametersMetaNames.LANGUAGES: ["en", "fr"],
        TextExtractionsV2ParametersMetaNames.AUTO_ROTATION_CORRECTION: True,
        TextExtractionsV2ParametersMetaNames.CREATE_EMBEDDED_IMAGES: "enabled_placeholder",
        TextExtractionsV2ParametersMetaNames.OUTPUT_DPI: 72,
        TextExtractionsV2ParametersMetaNames.KVP_MODE: "generic_with_semantic",
        TextExtractionsV2ParametersMetaNames.SEMANTIC_CONFIG: {
            "target_image_width": 1154,
            "enable_text_hints": True,
            "enable_generic_kvp": True,
            "schemas": schema
        },
    }

def run_text_extraction(client, source, target, parameters):
    extraction = TextExtractionsV2(api_client=client, project_id=PROJECT_ID)

    print("Starting job...")
    job_details = extraction.run_job(
        document_reference=source,
        results_reference=target,
        parameters=parameters,
        result_formats=[TextExtractionsV2ResultFormats.PLAIN_TEXT]
    )
    job_id = extraction.get_job_id(extraction_details=job_details)
    print(f"Job ID: {job_id}")
    return extraction, job_id

def wait_for_completion(extraction, job_id):
    print("Waiting for job completion...")
    while True:
        time.sleep(5)
        job_details = extraction.get_job_details(extraction_job_id=job_id)
        job_status = job_details["entity"]["results"]["status"]
        if job_status != "running":
            print(f"\nJob Status: {job_status}")
            return job_status
        print(".", end="", flush=True)


def run_extraction_job(file_name: str):
    steps_summary = {
        "client_initialized": False,
        "cos_connection": "",
        "source_target_refs_created": False,
        "extraction_job_id": "",
        "job_status": "",
        "error": None
    }

    try:
        print("# Step 1: Initialize Client")
        # Step 1: Initialize Client
        client = initialize_client()
        steps_summary["client_initialized"] = True

        print("# Step 2: Create or use existing COS connection")
        # Step 2: Create or use existing COS connection
        global CONNECTION_ASSET_ID
        if not CONNECTION_ASSET_ID:
            CONNECTION_ASSET_ID = create_cos_connection(client)
            steps_summary["cos_connection"] = f"Created: {CONNECTION_ASSET_ID}"
        else:
            steps_summary["cos_connection"] = f"Used existing: {CONNECTION_ASSET_ID}"

        print("# Step 3: Build data references")
        # Step 3: Build data references
        source_ref, target_ref = build_data_connections(CONNECTION_ASSET_ID, file_name)
        steps_summary["source_target_refs_created"] = True

        print("# Step 4: Prepare parameters and run job")
        # Step 4: Prepare parameters and run job
        parameters = get_extraction_parameters()
        extraction, job_id = run_text_extraction(client, source_ref, target_ref, parameters)
        steps_summary["extraction_job_id"] = job_id

        # Step 5: Wait for job completion
        #job_status = wait_for_completion(extraction, job_id)
        #steps_summary["job_status"] = job_status

    except Exception as e:
        steps_summary["error"] = str(e)

    return steps_summary


# ------------------------------
# Tools
# ------------------------------
@mcp.tool()
async def extract_text(file_name):
    """Extracts the text from the PNG file stored in Cloud Object Storage

    Uses watsonx.data to connect to COS bucket
    Uses watsonx.ai to extract the text from the PNG file
    Executes TextExtraction job in watsonx.ai runtime service

    Args:
        file_name: The name of the image file which is used to extract text from it

    Returns:
        str: A JSON string with status of the TextExtraction Job
    """    
    print(file_name)
    response = run_extraction_job(file_name)
    return response


def create_starlette_app(mcp_server: Server, *, debug: bool = False) -> Starlette:
    """Create an application that can serve the provided MCP server with SSE.
    
    Sets up a Starlette web application with routes for SSE (Server-Sent Events)
    communication with the MCP server.
    
    Args:
        mcp_server: The MCP server instance to connect
        debug: Whether to enable debug mode for the Starlette app
        
    Returns:
        A configured Starlette application
    """
    # Create an SSE transport with a base path for messages
    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request) -> None:
        """Handler for SSE connections.
        
        Establishes an SSE connection and connects it to the MCP server.
        
        Args:
            request: The incoming HTTP request
        """
        # Connect the SSE transport to the request
        async with sse.connect_sse(
                request.scope,
                request.receive,
                request._send,  # noqa: SLF001
        ) as (read_stream, write_stream):
            # Run the MCP server with the SSE streams
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )

    # Create and return the Starlette application with routes
    return Starlette(
        debug=debug,
        routes=[
            Route("/sse", endpoint=handle_sse),  # Endpoint for SSE connections
            Mount("/messages/", app=sse.handle_post_message),  # Endpoint for posting messages
        ],
    )


if __name__ == "__main__":
    # Get the underlying MCP server from the FastMCP instance
    mcp_server = mcp._mcp_server  # noqa: WPS437
    
    import argparse
    
    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(description='Run MCP server with configurable transport')
    # Allow choosing between stdio and SSE transport modes
    parser.add_argument('--transport', choices=['stdio', 'sse'], default='stdio', 
                        help='Transport mode (stdio or sse)')
    # Host configuration for SSE mode
    parser.add_argument('--host', default='0.0.0.0', 
                        help='Host to bind to (for SSE mode)')
    # Port configuration for SSE mode
    parser.add_argument('--port', type=int, default=8181, 
                        help='Port to listen on (for SSE mode)')
    args = parser.parse_args()

    # Launch the server with the selected transport mode
    if args.transport == 'stdio':
        # Run with stdio transport (default)
        # This mode communicates through standard input/output
        mcp.run(transport='stdio')
    else:
        # Run with SSE transport (web-based)
        # Create a Starlette app to serve the MCP server
        starlette_app = create_starlette_app(mcp_server, debug=True)
        # Start the web server with the configured host and port
        uvicorn.run(starlette_app, host=args.host, port=args.port)
