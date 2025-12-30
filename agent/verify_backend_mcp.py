import asyncio
import os
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server_script = os.path.join(os.getcwd(), "mcp-servers", "job-discovery", "server.py")
    server_params = StdioServerParameters(command=sys.executable, args=[server_script], env=None)
    
    print("TEST: Connecting to Job Discovery MCP...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("TEST: Calling 'search_jobs'...")
            result = await session.call_tool(
                "search_jobs",
                arguments={
                    "search_term": "Python",
                    "location": "Bangalore",
                    "results_wanted": 2,
                    "country_indeed": "India"
                }
            )
            
            content = result.content[0].text
            try:
                data = json.loads(content)
                if isinstance(data, list):
                    print(f"SUCCESS: Found {len(data)} jobs.")
                    print(f"First Job: {data[0].get('title')} at {data[0].get('company')}")
                elif "error" in data:
                    print(f"FAILURE: MCP returned error: {data['error']}")
                    print(f"Logs: {data.get('logs')}")
                else:
                    print(f"WARNING: Unexpected format: {type(data)}")
            except json.JSONDecodeError:
                print(f"FAILURE: Invalid JSON returned. Raw content:\n{content}")

if __name__ == "__main__":
    asyncio.run(main())
