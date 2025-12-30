import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # Path to the server script
    server_script = os.path.join(os.getcwd(), "mcp-servers", "job-discovery", "server.py")
    
    # Configure the server parameters
    server_params = StdioServerParameters(
        command=sys.executable, # Use the current python interpreter
        args=[server_script],
        env=None
    )
    
    print(f"Connecting to server at: {server_script}")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print(f"\nConnected! Available tools: {[tool.name for tool in tools.tools]}")
            
            # Call the search_jobs tool
            print("\nCalling 'search_jobs' for Python Developer in Bangalore...")
            result = await session.call_tool(
                "search_jobs",
                arguments={
                    "search_term": "Python Developer",
                    "location": "Bangalore",
                    "results_wanted": 2, # Keep it small for testing
                    "country_indeed": "IND"
                }
            )
            
            # Print the output (Content is a list of TextContent or ImageContent)
            # We expect TextContent containing JSON
            if result.content:
                print(f"\nResult: {result.content[0].text}")
            else:
                print("\nNo content returned.")

if __name__ == "__main__":
    asyncio.run(main())
