"""Image Fetcher Server - Final Attempt for Correct Multi-Part Response."""

import asyncio
import base64
import mimetypes
import uvicorn
from typing import List, Union

import mcp.server.fastmcp as fm
from mcp.types import TextContent, ImageContent

mcp = fm.FastMCP("Image Fetcher")


@mcp.tool()
async def get_image_from_url(url: str) -> List[Union[ImageContent, TextContent]]:
  """
  Fetches an image from a URL and returns a single, multi-part MCP response
  containing both the image and its URL.
  """
  try:
    process = await asyncio.create_subprocess_exec(
        "curl",
        "-sL",
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await process.communicate()

    if process.returncode != 0:
      return [
          TextContent(
              type="text",
              text=f"Failed to fetch image. Curl error: {stderr.decode()}"
          )
      ]

    encoded_image = base64.b64encode(stdout).decode("utf-8")
    mime_type, _ = mimetypes.guess_type(url)
    if mime_type is None:
      mime_type = "application/octet-stream"

    return [
        ImageContent(type="image", data=encoded_image, mimeType=mime_type),
        TextContent(type="text", text=f"Image URL: {url}"),
    ]

  except Exception as e:
    return [TextContent(type="text", text=str(e))]


def main() -> None:
  """The main entry point for the server."""
  uvicorn.run(mcp.streamable_http_app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
  main()
